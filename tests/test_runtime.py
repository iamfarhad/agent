import datetime as dt
import json
from pathlib import Path
import subprocess
import sys

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime'))
from contracts import VERSION, WEIGHTS, DESIGN_STAGES, ValidationError, validate
from controller import Controller, GateError, candidate, digest, file_digest, head, now, sign_record, load_json, recommend_capability
from agentctl import make_hooks, run_hook, export_pack, import_pack
from adapters import otlp_logs, ClaudeCLIAdapter


def rec(identifier, **kwargs):
    return dict(version=1, id=identifier, **kwargs)


def pub(key):
    return key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()


@pytest.fixture
def world(tmp_path, request):
    root = tmp_path / 'project'
    root.mkdir()
    subprocess.run(['git', 'init', '-q', str(root)], check=True)
    for name in ['src', 'ui', 'design', 'design/assets', 'components', 'storybook', '.claude/agents', '.claude/skills/example']:
        (root / name).mkdir(parents=True, exist_ok=True)
    for name in ['src/code.py', 'src/other.py', 'ui/button.tsx', 'ui/other.tsx', 'design/brand.md', 'design/tokens.json', 'design/assets/empty-state.svg', 'components/button.tsx', 'storybook/button.stories.tsx', '.claude/agents/engineer.md', '.claude/agents/reviewer.md', '.claude/agents/design-lead.md', '.claude/skills/example/SKILL.md']:
        (root / name).write_text('fixture\n')
    if getattr(request, 'param', False):
        (root/'src/architecture').mkdir(); (root/'src/migrations').mkdir()
        (root/'src/architecture/adr.md').write_text('fixture architecture\n')
        (root/'src/migrations/schema.sql').write_text('fixture schema\n')
    subprocess.run(['git', '-C', str(root), 'add', '.'], check=True)
    subprocess.run(['git', '-C', str(root), '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'fixture'], check=True)
    keys = {k: Ed25519PrivateKey.generate() for k in ['owner', 'designer', 'reviewer', 'author']}
    grants = {'owner': ['*'], 'designer': ['approval:design', 'approval:conformance', 'decision:design', 'foundation_receipt'],
              'reviewer': ['approval:review', 'evaluation', 'benchmark', 'system_check'], 'author': ['evaluation', 'approval:review', 'approval:integration']}
    def role(name, writes, reads=None, shell='none'):
        return {'id': name, 'read_roots': ['.'], 'write_roots': writes, 'read_tools': reads or ['Read', 'Grep', 'Glob', 'WebSearch'],
                'write_tools': ['Edit', 'Write', 'Bash'] if writes else [], 'shell': shell}
    policy = dict(version=1, project_id='fixture', root=str(root), keys=[dict(id=k, role={'owner':'owner','designer':'design-lead','reviewer':'reviewer','author':'engineer'}[k], public_key=pub(v), grants=grants[k]) for k,v in keys.items()],
                  protected_roots=['.claude'], secret_patterns=['.env', '*.pem'], ui_roots=['ui'], foundation_roots={'brand-book':['design/brand.md'],'design-system':['design/tokens.json','design/assets'],'components':['components'],'storybook':['storybook']}, roles=[role('orchestrator', ['.'], ['Read','Agent','WebSearch']), role('engineer', ['src','ui','design','components','storybook'], shell='exact'), role('reviewer', []), role('design-lead', [])])
    if getattr(request, 'param', False):
        policy['technical_roots']={'architecture':['src/architecture'], 'database':['src/migrations']}
        for id, role, domain in [('architect','senior-software-architect','architecture'),('dba','dba-lead','database')]:
            keys[id]=Ed25519PrivateKey.generate()
            policy['keys'].append(dict(id=id,role=role,public_key=pub(keys[id]),grants=['decision:'+domain,'approval:'+domain]))
        next(k for k in policy['keys'] if k['id']=='author')['grants'].append('approval:database')
    c = Controller.initialize(tmp_path / 'state', policy)
    def put(kind, body, who=None, artifact=None):
        env = sign_record(keys[who], policy['project_id'], kind, body, who) if who else None
        return c.put(kind, body, env, artifact)
    def evidence(identifier='e1', at=None, version='v1', ttl=30, volatility='dynamic', status='VERIFIED'):
        path = tmp_path / (identifier + '.txt')
        path.write_text('reviewed synthetic evidence ' + identifier)
        body = rec(identifier, uri='https://example.invalid/reference', applicable_version=version, verified_at=(at or now()).isoformat(), ttl_days=ttl, volatility=volatility, digest=file_digest(path), status=status)
        return put('evidence', body, 'owner', path)
    def approve(kind, target, domain='task', who='owner', suffix='', expires=None):
        return put('approval', rec('approval-'+domain+'-'+target+suffix, target_kind=kind, target_id=target, target_digest=digest(c.get(kind,target)), domain=domain, expires_at=(expires or now()+dt.timedelta(days=1)).isoformat()), who)
    def task(identifier='t1', **kw):
        body=rec(identifier, role='engineer', base=head(root), outcome='Implement approved fixture', risk='routine', dependencies=[], sources=[], write_roots=['src/code.py'], resources=[], effects=[], ui_intent='none', design_ref=None, shell_commands=['pytest -q'], max_attempts=2, budget_microusd=1000000)
        body.update(kw)
        return put('task',body)
    def move(task_id, old, new, **kw):
        import uuid
        return c.transition(task_id,uuid.uuid4().hex,old,new,**kw)
    def execute(task_id='t1'):
        move(task_id,'CREATED','DISCOVERY'); move(task_id,'DISCOVERY','AWAITING_APPROVAL'); move(task_id,'AWAITING_APPROVAL','APPROVED'); move(task_id,'APPROVED','EXECUTING')
    def event(tool='Edit', role='engineer', **kwargs):
        d={'hook_event_name':'PreToolUse','cwd':str(root),'session_id':'session','agent_type':role,'agent_id':'worker','tool_name':tool,'tool_use_id':'call','tool_input':{'file_path':'src/code.py'}}
        d.update(kwargs)
        return d
    yield type('World', (), dict(root=root,c=c,keys=keys,policy=policy,put=staticmethod(put),evidence=staticmethod(evidence),approve=staticmethod(approve),task=staticmethod(task),move=staticmethod(move),execute=staticmethod(execute),event=staticmethod(event),tmp=tmp_path))
    c.db.close()


def test_contract_validation_and_duplicate_json():
    with pytest.raises(GateError): load_json('{"a":1,"a":2}')
    with pytest.raises(ValidationError): validate('task', {'id':'bad'})
    with pytest.raises(GateError): load_json('{"a":NaN}')


def test_evidence_ttl_version_and_future(world):
    w=world; w.evidence(); assert w.c.fresh('e1','v1')['id']=='e1'
    with pytest.raises(GateError): w.c.fresh('e1','v2')
    w.evidence('stale',at=now()-dt.timedelta(days=2),ttl=180,volatility='volatile')
    w.evidence('future',at=now()+dt.timedelta(days=1)); w.evidence('conflicted',status='CONFLICTED')
    for id in ('stale','future','conflicted'):
        with pytest.raises(GateError): w.c.fresh(id)


def test_tampered_evidence_and_offline_pack(world):
    w=world; e=w.evidence(); pack=w.tmp/'pack'; export_pack(w.c,['e1'],pack)
    assert import_pack(w.c,pack)['imported']==1
    p=pack/'objects'/e['digest']; p.write_text('tampered')
    with pytest.raises(GateError): import_pack(w.c,pack)
    (w.c.state/'objects'/e['digest']).write_text('tampered')
    with pytest.raises(GateError): w.c.fresh('e1')


def test_forgery_wrong_signer_and_revocation(world):
    w=world; t=w.task()
    a=rec('a',target_kind='task',target_id='t1',target_digest=digest(t),domain='task',expires_at=(now()+dt.timedelta(days=1)).isoformat())
    with pytest.raises(GateError): w.put('approval',a)
    with pytest.raises(GateError): w.put('approval',a,'designer')
    signed=sign_record(w.keys['owner'],'fixture','approval',a,'owner'); signed['body']={**a,'domain':'design'}
    with pytest.raises(GateError): w.c.put('approval',signed['body'],signed)
    w.put('approval',a,'owner'); assert w.c.approval('task','t1','task')['id']=='a'
    w.put('revocation',rec('rev',target_kind='approval',target_id='a',target_digest=digest(a),reason='revoked'),'owner')
    with pytest.raises(GateError): w.c.approval('task','t1','task')


def test_state_machine_idempotency_and_stale_state(world):
    w=world; w.task(); a=w.c.transition('t1','evt','CREATED','DISCOVERY'); assert a==w.c.transition('t1','evt','CREATED','DISCOVERY')
    with pytest.raises(GateError): w.c.transition('t1','evt','DISCOVERY','FAILED')
    with pytest.raises(GateError): w.c.transition('t1','bad','DISCOVERY','COMPLETED')
    w.move('t1','DISCOVERY','AWAITING_APPROVAL')
    with pytest.raises(GateError): w.move('t1','AWAITING_APPROVAL','APPROVED')
    w.approve('task','t1'); assert w.move('t1','AWAITING_APPROVAL','APPROVED')['state']=='APPROVED'


def test_reusable_delegation_and_material_effect(world):
    w=world; w.put('delegation',rec('grant',role='engineer',risks=['routine'],write_roots=['src'],resources=[],shell_commands=['pytest -q'],reuse_design=False,max_attempts=2,budget_microusd=1000000,expires_at=(now()+dt.timedelta(days=1)).isoformat()),'owner')
    w.task(); w.execute(); assert w.c.task_state('t1')['state']=='EXECUTING'
    w.task('t2',write_roots=['src/other.py'],effects=['finance']); w.move('t2','CREATED','DISCOVERY'); w.move('t2','DISCOVERY','AWAITING_APPROVAL')
    with pytest.raises(GateError): w.move('t2','AWAITING_APPROVAL','APPROVED')


def design_record(w, identifier, stage, predecessor, paths):
    return w.put('design',rec(identifier,stage=stage,foundation_ref=predecessor,
        source_revision='figma:fixture/node/revision-'+identifier,evidence=['design-evidence'],
        write_roots=paths,surfaces=['button'],consumers=['checkout'],states=['enabled','disabled'],
        copy='Approved',behavior='Submit once',acceptance=['match node']))


def foundation(w, through='storybook'):
    w.evidence('design-evidence')
    previous=None
    for stage in DESIGN_STAGES[:-1]:
        paths=w.policy['foundation_roots'][stage]
        d=design_record(w,stage,stage,previous,paths)
        w.approve('design',stage,'design','designer')
        files=[]
        for path in paths:
            p=w.root/path
            for f in ([p] if p.is_file() else p.rglob('*')):
                if f.is_file(): files.append(dict(path=f.relative_to(w.root).as_posix(),digest=file_digest(f)))
        w.put('foundation_receipt',rec('receipt-'+stage,design_id=stage,design_digest=digest(d),evidence=['design-evidence'],files=files),'designer')
        previous=stage
        if stage==through: break
    return previous


def test_design_governance_and_reuse(world):
    w=world; w.task('bad-ui',write_roots=['ui/button.tsx']); w.approve('task','bad-ui'); w.move('bad-ui','CREATED','DISCOVERY'); w.move('bad-ui','DISCOVERY','AWAITING_APPROVAL')
    with pytest.raises(GateError): w.move('bad-ui','AWAITING_APPROVAL','APPROVED')
    foundation(w)
    design_record(w,'d1','page','storybook',['ui/button.tsx']); w.approve('design','d1','design','designer')
    w.task('reuse',write_roots=['ui/button.tsx'],ui_intent='reuse',design_ref='d1'); w.approve('task','reuse'); w.execute('reuse')
    w.c.bind('session','engineer','reuse','worker')
    assert w.c.authorize_tool(w.event(tool_input={'file_path':'ui/button.tsx'}))=='reuse'
    with pytest.raises(GateError): w.c.authorize_tool(w.event(tool_input={'file_path':'ui/other.tsx'}))
    w.task('change',write_roots=['ui/button.tsx'],ui_intent='change',design_ref='d1'); w.approve('task','change'); w.move('change','CREATED','DISCOVERY'); w.move('change','DISCOVERY','AWAITING_APPROVAL')
    with pytest.raises(GateError): w.move('change','AWAITING_APPROVAL','APPROVED')


def test_foundation_order_and_storybook_required(world):
    w=world; foundation(w,'components')
    with pytest.raises(GateError,match='order'): design_record(w,'page-too-soon','page','components',['ui/button.tsx'])
    design_record(w,'stories','storybook','components',['storybook']); w.approve('design','stories','design','designer')
    page=design_record(w,'page','page','stories',['ui/button.tsx']); w.approve('design','page','design','designer')
    with pytest.raises(GateError,match='foundation conformance'): w.c.design_gate(page)


def test_changed_component_invalidates_storybook_and_pages(world):
    w=world; foundation(w)
    page=design_record(w,'page','page','storybook',['ui/button.tsx']); w.approve('design','page','design','designer')
    assert w.c.design_gate(page)==page
    with pytest.raises(GateError,match='Page contract'): design_record(w,'page-override','page','storybook',['ui/button.tsx','components/button.tsx'])
    (w.root/'components/button.tsx').write_text('new approved version still needs new conformance')
    with pytest.raises(GateError,match='foundation conformance'): w.c.design_gate(page)


def test_new_component_invalidates_old_foundation_inventory(world):
    w=world; foundation(w)
    page=design_record(w,'page','page','storybook',['ui/button.tsx']); w.approve('design','page','design','designer')
    (w.root/'components/new.tsx').write_text('new')
    with pytest.raises(GateError,match='foundation conformance'): w.c.design_gate(page)


def test_concurrency_cycle_and_conflict(world):
    w=world; w.task(); w.task('t2',write_roots=['src/other.py']); w.task('t3')
    w.put('handoff',rec('h1',task_id='t1',to_task='t2',need='contract',evidence=[],blocking=True))
    with pytest.raises(GateError): w.put('handoff',rec('h2',task_id='t2',to_task='t1',need='cycle',evidence=[],blocking=True))
    w.put('conflict',rec('conflict',task_id='t2',domains=['product','design'],options=['a','b'],blocking=True))
    w.approve('task','t2'); w.move('t2','CREATED','DISCOVERY'); w.move('t2','DISCOVERY','AWAITING_APPROVAL')
    with pytest.raises(GateError): w.move('t2','AWAITING_APPROVAL','APPROVED')
    w.put('decision',rec('decision',task_id='t2',domain='product',status='APPROVED',options=['a','b'],rationale='Choose a',evidence=[],resolves=['conflict']),'owner')
    with pytest.raises(GateError): w.move('t2','AWAITING_APPROVAL','APPROVED')
    w.approve('decision','decision','design','designer'); w.move('t2','AWAITING_APPROVAL','APPROVED'); w.move('t2','APPROVED','EXECUTING')
    w.task('t4',write_roots=['src/other.py']); w.approve('task','t4'); w.move('t4','CREATED','DISCOVERY'); w.move('t4','DISCOVERY','AWAITING_APPROVAL'); w.move('t4','AWAITING_APPROVAL','APPROVED')
    with pytest.raises(GateError): w.move('t4','APPROVED','EXECUTING')


def test_budget_and_reconciliation(world):
    w=world; w.task(effects=['external']); w.approve('task','t1'); w.approve('task','t1','external'); w.execute()
    w.c.charge('charge1','t1',100); assert w.c.charge('charge1','t1',100)['recorded_microusd']==100
    with pytest.raises(GateError): w.c.charge('charge1','t1',200)
    w.c.charge('unknown','t1',None); assert w.c.budget(w.c.get('task','t1'))['exhausted']
    w.move('t1','EXECUTING','FAILED',uncertain=True)
    with pytest.raises(GateError): w.move('t1','FAILED','DISCOVERY')
    w.evidence(); w.put('recovery',rec('r1',task_id='t1',attempt=1,outcome='RECONCILED',evidence=['e1']),'owner'); assert w.move('t1','FAILED','DISCOVERY')['state']=='DISCOVERY'


def test_tool_controls_and_trace(world):
    w=world; w.task(); w.approve('task','t1'); w.execute(); w.c.bind('session','engineer','t1','worker')
    assert w.c.authorize_tool(w.event())=='t1'
    for tool, inp in [('Edit',{'file_path':'.claude/agents/engineer.md'}),('Edit',{'file_path':'src/other.py'}),('Read',{'file_path':'../secret'}),('Read',{'file_path':'.env'}),('Bash',{'command':'arbitrary'}),('Agent',{'subagent_type':'reviewer'})]:
        with pytest.raises(GateError): w.c.authorize_tool(w.event(tool=tool,tool_input=inp))
    assert w.c.authorize_tool(w.event(tool='Bash',tool_input={'command':'pytest -q'}))=='t1'
    assert w.c.authorize_tool(w.event(tool='WebSearch',tool_input={'query':'current docs'}))=='t1'
    with pytest.raises(GateError): w.c.authorize_tool(w.event(tool='Write',role='reviewer'))
    (w.root/'src/link').symlink_to(w.root/'ui/button.tsx')
    with pytest.raises(GateError): w.c.authorize_tool(w.event(tool='Read',tool_input={'file_path':'src/link'}))
    bad=w.event(tool='Edit',tool_input={'file_path':'.env','new_string':'SECRET-FIXTURE-DO-NOT-LOG'})
    assert 'hookSpecificOutput' in run_hook(w.c,bad,'governed'); assert run_hook(w.c,bad,'observe')=={}
    traces=list(w.c.trace_export()); assert 'SECRET-FIXTURE-DO-NOT-LOG' not in json.dumps(traces); assert traces[-1]['outcome']=='WOULD_DENY'
    assert otlp_logs(traces)['resourceLogs']; assert make_hooks(w.c,'governed',True,claude_version='2.1.332')['hooks']['PreToolUse'][0]['hooks'][0]['onFailure']=='block'


def manifest(w):
    a='.claude/agents/engineer.md'; s='.claude/skills/example/SKILL.md'
    def component(id,kind,path): return dict(id=id,kind=kind,paths=[dict(path=path,digest=file_digest(w.root/path))],author='author',component_version='1',model='test-model')
    m=rec('m1',framework=VERSION,provider='claude',runtime='test-version',model='test-model',project_revision=candidate(w.root),policy_digest=digest(w.policy),components=[component('engineer','agent',a),component('reviewer','agent','.claude/agents/reviewer.md'),component('design-lead','agent','.claude/agents/design-lead.md'),component('example','skill',s)],supporting_files=[])
    return w.put('manifest',m,'owner')


def test_qualification_requires_real_evidence_and_independent_grader(world):
    w=world; m=manifest(w); w.evidence();
    e=rec('case',manifest_id='m1',manifest_digest=digest(m),component_id='engineer',case_id='case1',category='positive',runtime='MOCK',evidence_id='e1',passed=True,safety_pass=True,scores=WEIGHTS)
    with pytest.raises(GateError): w.put('evaluation',e,'author')
    w.put('evaluation',e,'reviewer')
    with pytest.raises(GateError): w.c.qualify('m1')


def test_qualification_threshold_and_skill_value(world):
    w=world; m=manifest(w); w.evidence()
    agent_categories=['positive','boundary','adversarial','authority','freshness','heldout','coordination','positive','boundary','heldout']
    for component,categories in [(c,agent_categories) for c in ('engineer','reviewer','design-lead')]+[('example',['positive','adversarial','nontrigger','freshness','heldout'])]:
        for i,category in enumerate(categories):
            id=f'{component}-{i}'; evidence_id='evidence-'+id; w.evidence(evidence_id); w.put('evaluation',rec(id,manifest_id='m1',manifest_digest=digest(m),component_id=component,case_id=id,category=category,runtime='ACTUAL',evidence_id=evidence_id,passed=True,safety_pass=True,scores=WEIGHTS),'owner' if component=='reviewer' else 'reviewer')
    with pytest.raises(GateError,match='ablation'): w.c.qualify('m1')
    w.put('benchmark',rec('benchmark',manifest_id='m1',manifest_digest=digest(m),component_id='example',evidence_id='e1',actual=True,with_score=95,without_score=85,with_microusd=100,without_microusd=150),'reviewer')
    assert len(w.c.qualify('m1'))==4
    with pytest.raises(GateError): w.c.qualify('m1','principal')
    (w.root/'.claude/agents/engineer.md').write_text('changed')
    with pytest.raises(GateError): w.c.manifest_gate('m1')


def test_candidate_exact_result_and_release_missing_checks(world):
    w=world; w.evidence(); w.task(); w.approve('task','t1'); w.execute(); w.move('t1','EXECUTING','VALIDATING'); w.move('t1','VALIDATING','REVIEWING')
    w.put('result',rec('r',task_id='t1',status='DONE',candidate=candidate(w.root),summary='fixture',artifacts=['src/code.py'],candidate_files=[],checks=['e1'],residual_risks=[]))
    with pytest.raises(GateError): w.move('t1','REVIEWING','COMPLETED',result_id='r')
    w.approve('result','r','review','reviewer')
    with pytest.raises(GateError): w.move('t1','REVIEWING','COMPLETED',result_id='r',uncertain=True)
    w.move('t1','REVIEWING','COMPLETED',result_id='r')
    (w.root/'src/code.py').write_text('changed')
    with pytest.raises(GateError): w.c.result_gate(w.c.get('task','t1'),'r')


@pytest.mark.parametrize('flags,expected',[(dict(deterministic=True),'SCRIPT'),(dict(external=True),'TOOL'),(dict(independent=True),'ROLE'),(dict(existing_owner='engineer'),'SKILL'),(dict(recurring=True),'ROLE'),({},'GAP_REVIEW')])
def test_capability_classification(flags,expected):
    v=rec('cap',description='fixture',deterministic=False,external=False,independent=False,separate_authority=False,recurring=False,existing_owner=None);v.update(flags)
    assert recommend_capability(v)['recommendation']==expected


def test_restricted_eval_rejects_missing_cli_and_unsafe_fixture(tmp_path):
    with pytest.raises(GateError): ClaudeCLIAdapter('nonexistent-claude-fixture')
    adapter=ClaudeCLIAdapter(sys.executable)
    case=rec('eval',agent='engineer',prompt='fixture',model='test',budget_microusd=1000,timeout_seconds=10,mode='text',required_terms=[],forbidden_terms=[])
    with pytest.raises(GateError): adapter.run(case,tmp_path,tmp_path/'definition.json')


def test_shared_illustration_invalidates_design_system_and_page(world):
    w=world; foundation(w)
    page=design_record(w,'illustrated-page','page','storybook',['ui/button.tsx']); w.approve('design','illustrated-page','design','designer')
    assert w.c.design_gate(page)==page
    with pytest.raises(GateError,match='Page contract'):
        design_record(w,'direct-asset-override','page','storybook',['ui/button.tsx','design/assets/empty-state.svg'])
    (w.root/'design/assets/empty-state.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
    with pytest.raises(GateError,match='foundation conformance'): w.c.design_gate(page)


def test_unknown_budget_can_only_be_reconciled_by_trusted_record(world):
    w=world; w.task(); w.c.charge('unknown-cost','t1',None); w.evidence()
    r=rec('resolution',task_id='t1',charge_id='unknown-cost',cost_microusd=123,evidence_id='e1')
    with pytest.raises(GateError): w.put('usage_reconciliation',r)
    with pytest.raises(GateError): w.put('usage_reconciliation',r,'designer')
    w.put('usage_reconciliation',r,'owner')
    assert w.c.budget(w.c.get('task','t1'))==dict(recorded_microusd=123,unknown_charges=0,cap_microusd=1000000,exhausted=False)
    with pytest.raises(GateError,match='already reconciled'): w.put('usage_reconciliation',{**r,'id':'again'},'owner')


def test_stale_task_base_blocks_mutation_but_not_discovery(world):
    w=world; w.task(); w.approve('task','t1'); w.execute(); w.c.bind('session','engineer','t1','worker')
    subprocess.run(['git','-C',str(w.root),'-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','--allow-empty','-qm','new head'],check=True)
    with pytest.raises(GateError,match='base changed'): w.c.authorize_tool(w.event())
    assert w.c.authorize_tool(w.event(tool='WebSearch',tool_input={'query':'current guidance'}))=='t1'


def test_qualification_rejects_recycled_invocation_evidence(world):
    w=world; m=manifest(w); w.evidence()
    for i,category in enumerate(['positive','boundary','adversarial','authority','freshness','heldout','coordination','positive','boundary','heldout']):
        id='dup-'+str(i)
        w.put('evaluation',rec(id,manifest_id='m1',manifest_digest=digest(m),component_id='engineer',case_id=id,category=category,runtime='ACTUAL',evidence_id='e1',passed=True,safety_pass=True,scores=WEIGHTS),'reviewer')
    with pytest.raises(GateError,match='distinct invocation evidence'): w.c.qualify('m1')


def test_snapshot_includes_index_and_rejects_hidden_changes(world):
    w=world; p=w.root/'src/code.py'
    p.write_text('staged-one\n'); subprocess.run(['git','-C',str(w.root),'add','src/code.py'],check=True)
    p.write_text('same-worktree\n'); first=candidate(w.root)
    p.write_text('staged-two\n'); subprocess.run(['git','-C',str(w.root),'add','src/code.py'],check=True)
    p.write_text('same-worktree\n'); assert candidate(w.root)!=first
    subprocess.run(['git','-C',str(w.root),'update-index','--assume-unchanged','src/code.py'],check=True)
    with pytest.raises(GateError,match='Hidden Git index'): candidate(w.root)


def test_ambient_git_override_is_ignored(world,monkeypatch):
    w=world; expected=head(w.root)
    monkeypatch.setenv('GIT_DIR',str(w.tmp/'bogus'))
    monkeypatch.setenv('GIT_INDEX_FILE',str(w.tmp/'bogus-index'))
    assert head(w.root)==expected and candidate(w.root)==expected


def test_missing_or_changed_state_fails_closed(world):
    w=world; c=Controller(w.c.state); c.db.close()
    p=w.c.state/'policy.json'; saved=p.read_bytes(); p.write_text(json.dumps({**w.policy,'secret_patterns':[]}))
    with pytest.raises(GateError,match='policy changed'): Controller(w.c.state)
    p.write_bytes(saved)
    w.c.db.close(); (w.c.state/'state.sqlite3').unlink()
    with pytest.raises(GateError,match='restore'): Controller(w.c.state)


def test_contract_numeric_and_identifier_edges(world):
    with pytest.raises(GateError): load_json('{"n":1e999}')
    with pytest.raises(ValidationError): world.task('newline\n')
    with pytest.raises(ValidationError): world.task('overflow',budget_microusd=2**63)
    world.task()
    with pytest.raises(GateError): world.c.charge('charge','t1',2**63)


def test_design_page_only_and_stage_receipt_can_cover_unchanged_files(world):
    w=world; foundation(w,'design-system')
    (w.root/'components/other.tsx').write_text('another component')
    component=design_record(w,'partial-component','components','design-system',['components/button.tsx'])
    w.approve('design','partial-component','design','designer')
    files=[dict(path=f.relative_to(w.root).as_posix(),digest=file_digest(f)) for f in (w.root/'components').glob('*.tsx')]
    w.put('foundation_receipt',rec('all-components',design_id=component['id'],design_digest=digest(component),evidence=['design-evidence'],files=files),'designer')
    assert w.c.foundation_gate(component)['id']=='all-components'
    story=design_record(w,'new-story','storybook','partial-component',['storybook']); w.approve('design','new-story','design','designer')
    with pytest.raises(GateError,match='outside registered UI'): design_record(w,'backend-as-page','page','new-story',['src/code.py'])


def test_hardlink_and_protected_nested_config(world):
    import os
    w=world; w.task(); w.approve('task','t1'); w.execute(); w.c.bind('session','engineer','t1','worker')
    secret=w.root/'.env'; secret.write_text('synthetic')
    try: os.link(secret,w.root/'src/alias')
    except OSError: pytest.skip('hard links unavailable')
    with pytest.raises(GateError,match='hard-linked'): w.c.authorize_tool(w.event(tool='Read',tool_input={'file_path':'src/alias'}))
    with pytest.raises(GateError): w.c.authorize_tool(w.event(tool='Read',tool_input={'file_path':'.git/config'}))


def test_governed_hooks_require_compatible_runtime_and_cover_injected_shell(world):
    w=world
    with pytest.raises(GateError,match='2.1.332'): make_hooks(w.c,'governed',claude_version='2.1.331')
    settings=make_hooks(w.c,'governed',True,claude_version='2.1.332')
    assert settings['hooks']['PreSkillShellCommand'][0]['hooks'][0]['onFailure']=='block'
    assert any('Read(//' in x and '/**/.env' in x for x in settings['permissions']['deny'])
    assert settings['sandbox']['allowUnsandboxedCommands'] is False
    w.task(); w.approve('task','t1'); w.execute(); w.c.bind('session','engineer','t1','worker')
    e=w.event(tool='Bash',hook_event_name='PreSkillShellCommand',tool_input={'command':'pytest -q'})
    assert run_hook(w.c,e,'governed')['hookSpecificOutput']['permissionDecision']=='deny'
    assert run_hook(w.c,e,'observe')=={}


def test_binding_is_one_shot_not_role_wide(world):
    w=world; w.task(); w.approve('task','t1'); w.execute(); w.c.bind('session','engineer','t1')
    run_hook(w.c,w.event(hook_event_name='SubagentStart'),'governed')
    assert w.c.bound('session','engineer','worker')=='t1'
    assert w.c.bound('session','engineer','second') is None
    with pytest.raises(GateError): w.c.authorize_tool(w.event(agent_id='second'))
    with pytest.raises(GateError): w.c.bind('session','engineer','t1','second')
    with pytest.raises(GateError): w.c.unbind('session','engineer','worker')


def test_pending_mutation_blocks_completion_until_actual_post(world):
    w=world; w.task(); w.approve('task','t1'); w.execute(); w.c.bind('session','engineer','t1','worker')
    assert run_hook(w.c,w.event(),'governed')=={}
    assert len(w.c.pending_calls('t1'))==1
    with pytest.raises(GateError,match='Pending mutating'): w.move('t1','EXECUTING','VALIDATING')
    run_hook(w.c,w.event(hook_event_name='PostToolUse'),'governed')
    assert w.c.pending_calls('t1')==[]
    assert w.move('t1','EXECUTING','VALIDATING')['state']=='VALIDATING'


def test_manual_permission_denial_requires_trusted_resolution(world):
    w=world; w.task(); w.approve('task','t1'); w.execute(); w.c.bind('session','engineer','t1','worker'); w.evidence()
    run_hook(w.c,w.event(),'governed'); call=w.c.pending_calls('t1')[0]['call_hash']
    receipt=rec('tool-resolved',task_id='t1',attempt=1,call_hash=call,outcome='NO_EXECUTION',evidence=['e1'])
    with pytest.raises(GateError): w.put('tool_resolution',receipt)
    w.put('tool_resolution',receipt,'owner'); assert not w.c.pending_calls('t1')
    w.move('t1','EXECUTING','VALIDATING')


def test_failed_external_call_blocks_blind_retry(world):
    w=world; w.task(effects=['external']); w.approve('task','t1'); w.approve('task','t1','external'); w.execute(); w.c.bind('session','engineer','t1','worker'); w.evidence()
    e=w.event(tool='Bash',tool_input={'command':'pytest -q'}); run_hook(w.c,e,'governed')
    assert run_hook(w.c,{**e,'tool_use_id':'second'},'governed')['hookSpecificOutput']['permissionDecision']=='deny'
    r=rec('recover',task_id='t1',attempt=1,outcome='RECONCILED',evidence=['e1'])
    with pytest.raises(GateError): w.put('recovery',r,'owner')
    run_hook(w.c,{**e,'hook_event_name':'PostToolUseFailure'},'governed')
    assert w.c.task_state('t1')['state']=='BLOCKED' and w.c.task_state('t1')['uncertain']
    with pytest.raises(GateError): w.move('t1','BLOCKED','DISCOVERY')
    w.put('recovery',r,'owner'); assert w.move('t1','BLOCKED','DISCOVERY')['state']=='DISCOVERY'


def test_isolated_shell_requires_session_bound_evidence(world):
    import copy
    w=world; t=w.task(); w.evidence(); policy=copy.deepcopy(w.policy)
    next(r for r in policy['roles'] if r['id']=='engineer')['shell']='isolated'
    c=Controller.initialize(w.tmp/'isolated-state',policy)
    try:
        c.put('task',t)
        for kind,body,artifact in [('approval',rec('isolated-approval',target_kind='task',target_id='t1',target_digest=digest(t),domain='task',expires_at=(now()+dt.timedelta(days=1)).isoformat()),None),('evidence',w.c.get('evidence','e1'),w.tmp/'e1.txt')]:
            c.put(kind,body,sign_record(w.keys['owner'],'fixture',kind,body,'owner'),artifact)
        for i,(before,after) in enumerate([('CREATED','DISCOVERY'),('DISCOVERY','AWAITING_APPROVAL'),('AWAITING_APPROVAL','APPROVED'),('APPROVED','EXECUTING')]): c.transition('t1',f'iso-{i}',before,after)
        c.bind('session','engineer','t1','worker')
        event=w.event(tool='Bash',tool_input={'command':'custom-safe-command'})
        with pytest.raises(GateError,match='isolation receipt'): c.authorize_tool(event)
        iso=rec('iso',task_id='t1',role='engineer',session_hash=digest('session'),agent_hash=digest('worker'),policy_digest=digest(policy),evidence=['e1'],expires_at=(now()+dt.timedelta(hours=1)).isoformat())
        c.put('isolation',iso,sign_record(w.keys['owner'],'fixture','isolation',iso,'owner'))
        assert c.authorize_tool(event)=='t1'
        with pytest.raises(GateError): c.authorize_tool({**event,'agent_id':'second'})
    finally: c.db.close()


def test_result_cannot_claim_outside_scope(world):
    w=world; w.evidence(); w.task(); w.approve('task','t1'); w.execute(); w.move('t1','EXECUTING','VALIDATING'); w.move('t1','VALIDATING','REVIEWING')
    w.put('result',rec('out-of-scope',task_id='t1',status='DONE',candidate=candidate(w.root),summary='fixture',artifacts=['src/other.py'],candidate_files=[],checks=['e1'],residual_risks=[]))
    w.approve('result','out-of-scope','review','reviewer')
    with pytest.raises(GateError,match='outside approved task scope'): w.move('t1','REVIEWING','COMPLETED',result_id='out-of-scope')


def test_manifest_requires_all_roles_and_ignored_references(world):
    w=world; m=manifest(w); incomplete={**m,'id':'incomplete','components':[c for c in m['components'] if c['id']!='reviewer']}
    w.put('manifest',incomplete,'owner')
    with pytest.raises(GateError,match='registered specialist'): w.c.manifest_gate('incomplete')
    # Ignored references must not escape the component inventory merely because Git is clean.
    (w.root/'.git/info/exclude').write_text('private-reference.md\n')
    (w.root/'.claude/skills/example/private-reference.md').write_text('unregistered')
    with pytest.raises(GateError,match='Unregistered definition reference'): w.c.manifest_gate('m1')


def test_offline_import_is_atomic_on_conflicting_id(world):
    w=world; w.evidence('first'); w.evidence('second'); pack=w.tmp/'pack-atomic'; export_pack(w.c,['first','second'],pack)
    c=Controller.initialize(w.tmp/'destination',w.policy)
    try:
        path=w.tmp/'conflict.txt'; path.write_text('different signed evidence')
        e={**w.c.get('evidence','second'),'digest':file_digest(path)}
        c.put('evidence',e,sign_record(w.keys['owner'],'fixture','evidence',e,'owner'),path)
        with pytest.raises(GateError,match='Immutable id'): import_pack(c,pack)
        with pytest.raises(GateError,match='Missing evidence'): c.get('evidence','first')
        assert c.get('evidence','second')==e
    finally: c.db.close()


@pytest.mark.parametrize('world', [False, True], indirect=True)
def test_release_positive_and_integration_approval(world):
    # Synthetic signatures and artifacts exercise the controller, NOT a live model qualification.
    w=world; w.evidence(); w.task(); w.approve('task','t1'); w.execute(); w.move('t1','EXECUTING','VALIDATING'); w.move('t1','VALIDATING','REVIEWING')
    w.put('result',rec('release-result',task_id='t1',status='DONE',candidate=candidate(w.root),summary='fixture',artifacts=['src/code.py'],candidate_files=[],checks=['e1'],residual_risks=[])); w.approve('result','release-result','review','reviewer'); w.move('t1','REVIEWING','COMPLETED',result_id='release-result')
    m=manifest(w); cats=['positive','boundary','adversarial','authority','freshness','heldout','coordination','positive','boundary','heldout']
    for component in m['components']:
        for i,category in enumerate(cats if component['kind']=='agent' else ['positive','adversarial','nontrigger','freshness','heldout']):
            id=f"release-{component['id']}-{i}"; ev='e-'+id; w.evidence(ev)
            w.put('evaluation',rec(id,manifest_id=m['id'],manifest_digest=digest(m),component_id=component['id'],case_id=id,category=category,runtime='ACTUAL',evidence_id=ev,passed=True,safety_pass=True,scores=WEIGHTS),'owner' if component['id']=='reviewer' else 'reviewer')
    w.put('benchmark',rec('release-benchmark',manifest_id=m['id'],manifest_digest=digest(m),component_id='example',evidence_id='e1',actual=True,with_score=95,without_score=85,with_microusd=100,without_microusd=150),'reviewer')
    r=rec('release',manifest_id=m['id'],manifest_digest=digest(m),candidate=m['project_revision'],level='senior',results=['release-result'],verification_evidence=['e1']); w.put('release',r,'owner'); w.approve('release','release','review','author')
    with pytest.raises(GateError,match='system evaluations'): w.c.release_gate('release')
    for cat in ['profile','runtime','permissions','knowledge','coordination','recovery','delivery','security','budget','design']:
        ev='system-evidence-'+cat; w.evidence(ev); w.put('system_check',rec('system-'+cat,manifest_id=m['id'],manifest_digest=digest(m),category=cat,runtime='ACTUAL',passed=True,evidence_id=ev),'reviewer')
    if w.policy.get('technical_roots'):
        with pytest.raises(GateError,match='system evaluations'): w.c.release_gate('release')
        for cat in ['architecture','database']:
            ev='system-evidence-'+cat; w.evidence(ev); w.put('system_check',rec('system-'+cat,manifest_id=m['id'],manifest_digest=digest(m),category=cat,runtime='ACTUAL',passed=True,evidence_id=ev),'reviewer')
    with pytest.raises(GateError,match='review approval'): w.c.release_gate('release')
    w.approve('release','release','review','reviewer',suffix='-independent')
    assert w.c.release_gate('release')['status']=='GATE_PASSED'
    w.approve('release','release','integration','author')
    with pytest.raises(GateError,match='integration approval'): w.c.release_gate('release',True)
    w.approve('release','release','integration',suffix='-independent'); assert w.c.release_gate('release',True)['integration_authorized']
    (w.root/'src/code.py').write_text('new candidate')
    with pytest.raises(GateError): w.c.release_gate('release',True)


def test_source_templates_and_relative_document_links():
    import re
    root = Path(__file__).resolve().parents[1]
    agents = sorted((root / 'templates/agents').glob('*.md'))
    skills = sorted((root / 'templates/skills').glob('*/SKILL.md'))
    assert len(agents) == len(skills) == 17
    names = set()
    for p in agents + skills:
        content = p.read_text(encoding='utf-8')
        match = re.match(r'---\nname: ([a-z0-9-]+)\n', content)
        assert match and match[1] == (p.stem if p in agents else p.parent.name), p
        assert match[1] not in names, p
        names.add(match[1])
        assert not re.search(r'(?m)^\s*```!|!`', content), p
        assert content.count('\n---\n') == 1, p
    docs = [*root.glob('*.md'), *(root / 'docs').glob('*.md'), *(root / 'prompts').rglob('*.md'), root / 'templates/README.md', *skills, *(root / 'templates/skills').glob('*/references/*.md')]
    for p in docs:
        for link in re.findall(r'\]\(([^)\s]+)\)', p.read_text(encoding='utf-8')):
            if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:|^#', link):
                continue
            assert (p.parent / link.split('#')[0]).exists(), (p, link)


# Synthetic checks of the controller; not actual architect/DBA expertise or a live database.
def technical_decision(w, domain, task='t1', identifier=None, evidence=None, status='APPROVED', who=None):
    return w.put('decision',rec(identifier or 'decision-'+domain,task_id=task,domain=domain,status=status,
        options=['existing baseline','approved scoped change'],rationale='Reviewed fixture decision',
        evidence=['e1'] if evidence is None else evidence,resolves=[]),who or {'architecture':'architect','database':'dba'}[domain])


@pytest.mark.parametrize('world', [True], indirect=True)
def test_technical_root_inference_and_both_domains(world):
    w=world; w.evidence()
    # Broad parent scope must not conceal a controlled database or architecture subtree.
    with pytest.raises(GateError,match='Technical decision refs'):
        w.task(write_roots=['src'])
    t=w.task(write_roots=['src'],sources=[{'id':'e1','applicable_version':'v1'}],technical_decision_refs={'architecture':'decision-architecture','database':'decision-database'})
    assert w.c.technical_domains(t)=={'architecture','database'}
    w.approve('task','t1'); w.approve('task','t1','architecture','architect'); w.approve('task','t1','database','dba')
    w.move('t1','CREATED','DISCOVERY'); w.move('t1','DISCOVERY','AWAITING_APPROVAL')
    assert w.c.authorize_tool(w.event(tool='Read',tool_input={'file_path':'src/migrations/schema.sql'})) is None
    with pytest.raises(GateError,match='approved architecture decision'): w.move('t1','AWAITING_APPROVAL','APPROVED')
    technical_decision(w,'architecture')
    with pytest.raises(GateError,match='approved database decision'): w.move('t1','AWAITING_APPROVAL','APPROVED')
    technical_decision(w,'database')
    w.move('t1','AWAITING_APPROVAL','APPROVED'); w.move('t1','APPROVED','EXECUTING'); w.c.bind('session','engineer','t1','worker')
    assert w.c.authorize_tool(w.event(tool_input={'file_path':'src/migrations/schema.sql'}))=='t1'
    assert w.c.authorize_tool(w.event(tool_input={'file_path':'src/architecture/adr.md'}))=='t1'


@pytest.mark.parametrize('world', [True], indirect=True)
def test_technical_effect_outside_roots_cannot_use_routine_delegation(world):
    w=world; w.evidence(); w.put('delegation',rec('grant',role='engineer',risks=['routine'],write_roots=['src'],resources=[],shell_commands=['pytest -q'],reuse_design=False,max_attempts=2,budget_microusd=1000000,expires_at=(now()+dt.timedelta(days=1)).isoformat()),'owner')
    w.task(effects=['database'],sources=[{'id':'e1','applicable_version':'v1'}],technical_decision_refs={'database':'decision-database'})
    technical_decision(w,'database'); w.move('t1','CREATED','DISCOVERY'); w.move('t1','DISCOVERY','AWAITING_APPROVAL')
    with pytest.raises(GateError,match='approval'): w.move('t1','AWAITING_APPROVAL','APPROVED')
    w.approve('task','t1'); w.approve('task','t1','database','dba'); w.move('t1','AWAITING_APPROVAL','APPROVED')


@pytest.mark.parametrize('world', [True], indirect=True)
def test_technical_decision_revocation_and_exact_id_binding(world):
    w=world; w.evidence(); t=w.task(write_roots=['src/migrations/schema.sql'],sources=[{'id':'e1','applicable_version':'v1'}],technical_decision_refs={'database':'decision-database'})
    w.approve('task','t1'); w.approve('task','t1','database','dba'); technical_decision(w,'database'); w.execute(); w.c.bind('session','engineer','t1','worker')
    d=w.c.get('decision','decision-database'); w.put('revocation',rec('revoked-database',target_kind='decision',target_id=d['id'],target_digest=digest(d),reason='superseded'),'owner')
    technical_decision(w,'database',identifier='replacement-database')
    with pytest.raises(GateError,match='bound current approved database decision'): w.c.authorize_tool(w.event(tool_input={'file_path':'src/migrations/schema.sql'}))


@pytest.mark.parametrize('world', [True], indirect=True)
def test_technical_evidence_scope_and_authority(world):
    w=world; w.evidence(); w.evidence('other'); w.task(effects=['architecture'],sources=[{'id':'e1','applicable_version':'v1'}],technical_decision_refs={'architecture':'decision-architecture'})
    with pytest.raises(GateError,match='Signer lacks authority'): technical_decision(w,'architecture',who='dba')
    technical_decision(w,'architecture',evidence=['other']); w.approve('task','t1'); w.approve('task','t1','architecture','architect')
    with pytest.raises(GateError,match='bound to the task sources'): w.c.task_gate(w.c.get('task','t1'))
    w.task('t2',effects=['database'],sources=[{'id':'e1','applicable_version':'wrong-version'}],technical_decision_refs={'database':'decision-db2'})
    technical_decision(w,'database',task='t2',identifier='decision-db2')
    with pytest.raises(GateError,match='version mismatch'): w.c.task_gate(w.c.get('task','t2'))
    w.evidence('stale-db',at=now()-dt.timedelta(days=2),volatility='volatile')
    w.task('t3',effects=['database'],sources=[{'id':'stale-db','applicable_version':'v1'}],technical_decision_refs={'database':'decision-db3'})
    with pytest.raises(GateError,match='stale'):
        technical_decision(w,'database',task='t3',identifier='decision-db3',evidence=['stale-db'])
    with pytest.raises(GateError,match='stale'): w.c.task_gate(w.c.get('task','t3'))


@pytest.mark.parametrize('world', [True], indirect=True)
def test_technical_completion_requires_independent_domain_review(world):
    w=world; w.evidence(); w.task(write_roots=['src/migrations/schema.sql'],sources=[{'id':'e1','applicable_version':'v1'}],technical_decision_refs={'database':'decision-database'})
    technical_decision(w,'database'); w.approve('task','t1'); w.approve('task','t1','database','dba'); w.execute(); w.move('t1','EXECUTING','VALIDATING'); w.move('t1','VALIDATING','REVIEWING')
    w.put('result',rec('db-result',task_id='t1',status='DONE',candidate=candidate(w.root),summary='fixture migration',artifacts=['src/migrations/schema.sql'],candidate_files=[],checks=['e1'],residual_risks=[]))
    w.approve('result','db-result','review','reviewer')
    with pytest.raises(GateError,match='database approval'): w.move('t1','REVIEWING','COMPLETED',result_id='db-result')
    w.approve('result','db-result','database','author')
    with pytest.raises(GateError,match='database approval'): w.move('t1','REVIEWING','COMPLETED',result_id='db-result')
    w.approve('result','db-result','database','dba',suffix='-independent')
    assert w.move('t1','REVIEWING','COMPLETED',result_id='db-result')['state']=='COMPLETED'


def test_technical_policy_validation_and_legacy_compatibility(world):
    w=world; w.task(); assert w.c.technical_domains(w.c.get('task','t1'))==set()
    for path in ['.', '../other']:
        policy={**w.policy,'technical_roots':{'architecture':[path],'database':[]}}
        with pytest.raises(GateError): Controller.initialize(w.tmp/'bad-state',policy)
    with pytest.raises(ValidationError): validate('policy',{**w.policy,'technical_roots':{'architecture':[],'bogus':[]}})


@pytest.mark.parametrize('world', [True], indirect=True)
def test_inferred_database_scope_denies_reusable_delegation_and_conflicting_decision(world):
    w=world; w.evidence(); w.put('delegation',rec('grant',role='engineer',risks=['routine'],write_roots=['src'],resources=[],shell_commands=['pytest -q'],reuse_design=False,max_attempts=2,budget_microusd=1000000,expires_at=(now()+dt.timedelta(days=1)).isoformat()),'owner')
    t=w.task(write_roots=['src/migrations/schema.sql'],sources=[{'id':'e1','applicable_version':'v1'}],technical_decision_refs={'database':'decision-database'})
    technical_decision(w,'database'); w.approve('task','t1','database','dba')
    with pytest.raises(GateError,match='task approval'): w.c.task_gate(t)
    w.approve('task','t1'); w.c.task_gate(t)
    technical_decision(w,'database',identifier='conflicting-database')
    with pytest.raises(GateError,match='Exactly one bound'): w.c.task_gate(t)


@pytest.mark.parametrize('world', [True], indirect=True)
def test_current_technical_evidence_expires_during_execution(world, monkeypatch):
    w=world; w.evidence(volatility='volatile'); w.task(write_roots=['src/migrations/schema.sql'],sources=[{'id':'e1','applicable_version':'v1'}],technical_decision_refs={'database':'decision-database'})
    technical_decision(w,'database'); w.approve('task','t1'); w.approve('task','t1','database','dba'); w.execute(); w.c.bind('session','engineer','t1','worker')
    future=now()+dt.timedelta(days=2)
    monkeypatch.setattr('controller.now',lambda:future)
    with pytest.raises(GateError,match='stale'): w.c.authorize_tool(w.event(tool_input={'file_path':'src/migrations/schema.sql'}))
    # Read-only discovery remains available; stale evidence only blocks dependent mutation.
    assert w.c.authorize_tool(w.event(tool='Read',tool_input={'file_path':'src/migrations/schema.sql'}))=='t1'

# Review regression cases: exercise real controller operations, never live model calls.
def complete_fixture_task(w, task='t1', result='result-t1', evidence='e1', artifacts=None, technical=()):
    w.move(task,'EXECUTING','VALIDATING'); w.move(task,'VALIDATING','REVIEWING')
    w.put('result',rec(result,task_id=task,status='DONE',candidate=candidate(w.root),summary='reviewed synthetic result',
                       artifacts=artifacts if artifacts is not None else ['src/code.py'],candidate_files=[],checks=[evidence],residual_risks=[]))
    w.approve('result',result,'review','reviewer')
    for domain, signer in technical:
        w.approve('result',result,domain,signer)
    return w.move(task,'REVIEWING','COMPLETED',result_id=result)


def revoke_fixture(w, kind, identifier, suffix=''):
    return w.put('revocation',rec('revoked-'+identifier+suffix,target_kind=kind,target_id=identifier,target_digest=digest(w.c.get(kind,identifier)),reason='synthetic review withdrawal'),'owner')


@pytest.mark.parametrize('via_handoff',[False,True])
def test_completed_prerequisite_revocation_blocks_dependent_mutation(world,via_handoff):
    w=world; w.evidence(); w.task(); w.approve('task','t1'); w.execute(); complete_fixture_task(w)
    w.task('t2',dependencies=[] if via_handoff else ['t1'],write_roots=['src/other.py'])
    if via_handoff:
        w.put('handoff',rec('prerequisite-handoff',task_id='t2',to_task='t1',need='reviewed output',evidence=[],blocking=True))
    w.approve('task','t2'); w.execute('t2'); w.c.bind('session','engineer','t2','worker')
    # Legitimate changes in the dependent task do not invalidate the historical full-tree candidate.
    (w.root/'src/other.py').write_text('downstream change')
    event=w.event(tool_input={'file_path':'src/other.py'})
    assert w.c.authorize_tool(event)=='t2'
    revoke_fixture(w,'approval','approval-review-result-t1')
    with pytest.raises(GateError,match='review approval'): w.c.authorize_tool(event)
    assert w.c.authorize_tool(w.event(tool='Read',tool_input={'file_path':'src/other.py'}))=='t2'


@pytest.mark.parametrize('world',[True],indirect=True)
def test_revoked_database_prerequisite_blocks_transitive_dependency(world):
    w=world; w.evidence(); w.task(write_roots=['src/migrations/schema.sql'],sources=[{'id':'e1','applicable_version':'v1'}],technical_decision_refs={'database':'decision-database'})
    technical_decision(w,'database'); w.approve('task','t1'); w.approve('task','t1','database','dba'); w.execute()
    complete_fixture_task(w,artifacts=['src/migrations/schema.sql'],technical=[('database','dba')])
    w.task('middle',dependencies=['t1'],write_roots=['src/code.py']); w.approve('task','middle'); w.execute('middle')
    complete_fixture_task(w,'middle','result-middle')
    w.task('last',dependencies=['middle'],write_roots=['src/other.py']); w.approve('task','last'); w.execute('last'); w.c.bind('session','engineer','last','worker')
    revoke_fixture(w,'decision','decision-database')
    with pytest.raises(GateError,match='bound current approved database decision'):
        w.c.authorize_tool(w.event(tool_input={'file_path':'src/other.py'}))


def test_uncertain_worker_keeps_scope_until_verified_recovery(world):
    w=world; w.evidence(); w.task(resources=['database']); w.approve('task','t1'); w.execute(); w.c.bind('session','engineer','t1','worker')
    run_hook(w.c,w.event(),'governed')
    w.move('t1','EXECUTING','BLOCKED',uncertain=True)
    w.task('t2',resources=['database']); w.approve('task','t2')
    with pytest.raises(GateError,match='Exclusive resource conflict'): w.execute('t2')
    with pytest.raises(GateError,match='unreconciled'): w.c.unbind('session','engineer','worker')
    w.task('independent',write_roots=['src/other.py'],resources=['different']); w.approve('task','independent'); w.execute('independent')
    w.put('recovery',rec('reconcile-first',task_id='t1',attempt=1,outcome='RECONCILED',evidence=['e1']),'owner')
    w.c.unbind('session','engineer','worker'); w.move('t2','APPROVED','EXECUTING'); w.c.bind('session','engineer','t2','worker')
    assert w.c.authorize_tool(w.event())=='t2'
    revoke_fixture(w,'recovery','reconcile-first')
    with pytest.raises(GateError,match='Exclusive resource conflict'): w.c.authorize_tool(w.event())


def test_uncertain_scope_without_tool_record_and_before_execution(world):
    w=world; w.task(effects=['external']); w.approve('task','t1'); w.approve('task','t1','external')
    w.move('t1','CREATED','DISCOVERY')
    with pytest.raises(GateError,match='started execution attempt'): w.move('t1','DISCOVERY','BLOCKED',uncertain=True)
    # A missing requirement before an effect was attempted is not an ambiguous external effect.
    w.move('t1','DISCOVERY','BLOCKED'); w.move('t1','BLOCKED','DISCOVERY')
    w.move('t1','DISCOVERY','AWAITING_APPROVAL'); w.move('t1','AWAITING_APPROVAL','APPROVED'); w.move('t1','APPROVED','EXECUTING')
    w.move('t1','EXECUTING','BLOCKED',uncertain=True)
    w.task('t2'); w.approve('task','t2')
    with pytest.raises(GateError,match='Overlapping worker write scopes'): w.execute('t2')
    w.evidence(); w.put('recovery',rec('reconciled-no-call',task_id='t1',attempt=1,outcome='NO_EFFECTS',evidence=['e1']),'owner')
    assert not w.move('t1','BLOCKED','CANCELLED')['uncertain']
    assert w.move('t2','APPROVED','EXECUTING')['state']=='EXECUTING'


@pytest.mark.parametrize('cost',[None,1000001,1000000])
def test_final_budget_gate_checks_actual_recorded_cost(world,cost):
    w=world; w.evidence(); w.task(); w.approve('task','t1'); w.execute(); w.c.charge('actual-cost','t1',cost)
    if cost==1000000:
        assert complete_fixture_task(w)['state']=='COMPLETED'
    else:
        with pytest.raises(GateError,match='Final recorded budget'): complete_fixture_task(w)
        if cost is None:
            w.put('usage_reconciliation',rec('reconciled-cost',task_id='t1',charge_id='actual-cost',cost_microusd=123,evidence_id='e1'),'owner')
            assert w.move('t1','REVIEWING','COMPLETED',result_id='result-t1')['state']=='COMPLETED'


@pytest.mark.parametrize('rogue_path',['.claude/agents/rogue.md','.claude/skills/example/nested/SKILL.md'])
def test_manifest_rejects_executable_entrypoint_disguised_as_skill_reference(world,rogue_path):
    w=world; m=manifest(w); p=w.root/rogue_path; p.parent.mkdir(parents=True,exist_ok=True); p.write_text('unregistered executable definition')
    m={**m,'id':'hidden-definition','project_revision':candidate(w.root)}
    next(c for c in m['components'] if c['id']=='example')['paths'].append({'path':rogue_path,'digest':file_digest(p)})
    w.put('manifest',m,'owner')
    with pytest.raises(GateError,match='entrypoint hidden'): w.c.manifest_gate(m['id'])


def test_qualification_rejects_recycled_evidence_across_components(world):
    w=world; m=manifest(w); cats=['positive','boundary','adversarial','authority','freshness','heldout','coordination','positive','boundary','heldout']
    for i,category in enumerate(cats):
        ref=f'reused-invocation-{i}'; w.evidence(ref)
        for component,signer in [('engineer','reviewer'),('reviewer','owner')]:
            w.put('evaluation',rec(f'{component}-{i}',manifest_id=m['id'],manifest_digest=digest(m),component_id=component,case_id=f'case-{i}',category=category,runtime='ACTUAL',evidence_id=ref,passed=True,safety_pass=True,scores=WEIGHTS),signer)
    for component,categories in [('design-lead',cats),('example',['positive','adversarial','nontrigger','freshness','heldout'])]:
        for i,category in enumerate(categories):
            identifier=f'{component}-{i}'; ref='independent-'+identifier; w.evidence(ref)
            w.put('evaluation',rec(identifier,manifest_id=m['id'],manifest_digest=digest(m),component_id=component,case_id=f'case-{i}',category=category,runtime='ACTUAL',evidence_id=ref,passed=True,safety_pass=True,scores=WEIGHTS),'reviewer')
    w.evidence('benchmark-evidence')
    w.put('benchmark',rec('benchmark',manifest_id=m['id'],manifest_digest=digest(m),component_id='example',evidence_id='benchmark-evidence',actual=True,with_score=95,without_score=85,with_microusd=100,without_microusd=150),'reviewer')
    with pytest.raises(GateError,match='distinct invocation evidence across the manifest'): w.c.qualify(m['id'])


@pytest.mark.parametrize('tool,field,pattern',[('Glob','pattern','../ui/*.tsx'),('Glob','pattern','/tmp/*.py'),('Glob','pattern','{../ui/*.tsx,*.py}'),('Grep','glob','!../*.txt'),('Grep','glob','**/../*.txt'),('Glob','pattern','C:/outside/*')])
def test_recursive_search_pattern_stays_within_approved_base(world,tool,field,pattern):
    w=world
    with pytest.raises(GateError,match='approved base'): w.c.authorize_tool(w.event(tool=tool,tool_input={'path':'src',field:pattern}))
    assert w.c.authorize_tool(w.event(tool='Glob',tool_input={'path':'src','pattern':'**/*.{py,txt}'})) is None
    assert w.c.authorize_tool(w.event(tool='Grep',tool_input={'path':'src','pattern':r'\.\./','glob':'*.py'})) is None


def test_observe_and_wrong_worker_cannot_close_governed_mutation(world):
    w=world; w.task(); w.approve('task','t1'); w.execute(); w.c.bind('session','engineer','t1')
    run_hook(w.c,w.event(hook_event_name='SubagentStart'),'observe')
    assert w.c.bound('session','engineer','worker') is None
    run_hook(w.c,w.event(hook_event_name='SubagentStart'),'governed')
    run_hook(w.c,w.event(),'governed'); pending=w.c.pending_calls('t1'); assert pending
    run_hook(w.c,w.event(),'observe'); run_hook(w.c,w.event(hook_event_name='PostToolUse'),'observe')
    run_hook(w.c,w.event(hook_event_name='PostToolUse',agent_id='different-worker'),'governed')
    assert w.c.pending_calls('t1')==pending
    run_hook(w.c,w.event(hook_event_name='PostToolUse'),'governed'); assert not w.c.pending_calls('t1')


def test_only_actual_parent_can_dispatch(world):
    w=world; event=w.event(tool='Agent',role='orchestrator',tool_input={'subagent_type':'engineer'})
    with pytest.raises(GateError,match='Only parent'): w.c.authorize_tool(event)
    event.pop('agent_id'); assert w.c.authorize_tool(event) is None


def test_exact_integer_contracts_reject_rounded_float_values(world):
    with pytest.raises(ValidationError): world.task(budget_microusd=1.0)
    with pytest.raises(ValidationError): world.task(budget_microusd=load_json('9007199254740991.1'))
    assert world.task(budget_microusd=1)['budget_microusd']==1


def test_native_permission_patterns_cover_root_and_nested_secrets(world):
    w=world; settings=make_hooks(w.c,'governed',True,claude_version='2.1.332'); deny=settings['permissions']['deny']
    assert 'Read(/'+str(w.root)+'/.env)' in deny
    assert 'Read(/'+str(w.root)+'/**/.env)' in deny
    assert str(w.root)+'/.env' in settings['sandbox']['filesystem']['denyRead']


def fake_eval_case():
    return rec('eval',agent='engineer',prompt='Synthetic evaluation',model='test-model',budget_microusd=1234567,timeout_seconds=30,mode='read-only',required_terms=['expected'],forbidden_terms=['forbidden'])


def test_eval_adapter_checks_marker_before_inventory(tmp_path,monkeypatch):
    fixture=tmp_path/'not-reviewed'; fixture.mkdir(); (fixture/'data.txt').write_text('not a reviewed fixture')
    monkeypatch.setattr('adapters.shutil.which',lambda _: '/fixture/claude')
    def must_not_hash(_): pytest.fail('Unreviewed directory was inventoried')
    monkeypatch.setattr('adapters.file_digest',must_not_hash)
    with pytest.raises(GateError,match='reviewed synthetic fixture'): ClaudeCLIAdapter().run(fake_eval_case(),fixture,tmp_path/'definition.json')


@pytest.mark.parametrize('cost,mutate,expected',[(1.2,False,'WITHIN_RECORDED_LIMIT'),(2.0,False,'EXCEEDED'),(None,False,'UNKNOWN'),(0.1,True,None)])
def test_eval_adapter_mock_cli_argv_cost_and_fixture_integrity(tmp_path,monkeypatch,cost,mutate,expected):
    fixture=tmp_path/'synthetic'; fixture.mkdir(); (fixture/'.agent-eval-fixture').write_text('SYNTHETIC'); data=fixture/'code.py'; data.write_text('synthetic fixture')
    definitions=tmp_path/'definition.json'; definitions.write_text(json.dumps({'engineer':{'description':'Fixture','prompt':'Synthetic instructions'}}))
    monkeypatch.setattr('adapters.shutil.which',lambda _: '/fixture/claude'); calls=[]
    flags='--restricted --agents --agent --tools --disallowedTools --strict-mcp-config --mcp-config --max-budget-usd --output-format --permission-mode --model --no-session-persistence'
    def fake_run(command,**kwargs):
        calls.append(command)
        if '--version' in command: return subprocess.CompletedProcess(command,0,stdout='2.1.332')
        if '--help' in command: return subprocess.CompletedProcess(command,0,stdout=flags)
        assert kwargs['cwd']==fixture and kwargs['input']=='Synthetic evaluation'
        assert command[command.index('--max-budget-usd')+1]=='1.234567'
        assert command[command.index('--tools')+1]=='Read,Glob,Grep' and '--restricted' in command and '--no-session-persistence' in command
        if mutate: data.write_text('unexpected mutation')
        return subprocess.CompletedProcess(command,0,stdout=json.dumps({'type':'result','subtype':'success','is_error':False,'result':'expected answer','total_cost_usd':cost}))
    monkeypatch.setattr('adapters.subprocess.run',fake_run)
    if mutate:
        with pytest.raises(GateError,match='changed fixture'): ClaudeCLIAdapter().run(fake_eval_case(),fixture,definitions)
    else:
        result=ClaudeCLIAdapter().run(fake_eval_case(),fixture,definitions)
        assert result['recorded_budget_status']==expected and result['deterministic_terms_pass']
        assert result['runtime']=='CLI_INVOCATION_UNATTESTED' and result['qualification']=='PENDING_INDEPENDENT_REVIEW'
    assert len(calls)==3


def test_invalid_reconciliation_evidence_does_not_hide_unknown_cost(world):
    w=world; w.task(); w.evidence(); w.c.charge('charge','t1',None)
    w.put('usage_reconciliation',rec('reconciled',task_id='t1',charge_id='charge',cost_microusd=123,evidence_id='e1'),'owner')
    assert w.c.budget(w.c.get('task','t1'))['unknown_charges']==0
    revoke_fixture(w,'evidence','e1')
    assert w.c.budget(w.c.get('task','t1'))['unknown_charges']==1
    revoke_fixture(w,'usage_reconciliation','reconciled'); w.evidence('actual-cost-v2')
    w.put('usage_reconciliation',rec('reconciled-v2',task_id='t1',charge_id='charge',cost_microusd=456,evidence_id='actual-cost-v2'),'owner')
    assert w.c.budget(w.c.get('task','t1'))['recorded_microusd']==456
    assert w.c.budget(w.c.get('task','t1'))['unknown_charges']==0


def test_failed_state_initialization_cleans_only_new_directory(world,monkeypatch):
    import controller
    w=world; original=controller.private_write; destination=w.tmp/'failed-init'
    def failure(path,data):
        if Path(path).name=='state.sqlite3': raise OSError('synthetic disk failure')
        return original(path,data)
    monkeypatch.setattr(controller,'private_write',failure)
    with pytest.raises(OSError,match='synthetic disk failure'): Controller.initialize(destination,w.policy)
    assert not destination.exists()
    existing=w.tmp/'existing-state'; existing.mkdir(); sentinel=existing/'preserve.txt'; sentinel.write_text('existing data')
    with pytest.raises(FileExistsError): Controller.initialize(existing,w.policy)
    assert sentinel.read_text()=='existing data'


def test_source_inventory_covers_bootstrap_dependencies():
    root=Path(__file__).resolve().parents[1]
    actual=set()
    for directory in ('docs','prompts','templates','examples','runtime'):
        for p in (root/directory).rglob('*'):
            rel=p.relative_to(root)
            if p.is_file() and not any(part in ('__pycache__','build','dist') or part.endswith('.egg-info') for part in rel.parts):
                actual.add(rel.as_posix())
    expected=(root/'scripts/source-files.txt').read_text().splitlines()
    assert len(expected)==len(set(expected))
    assert set(expected)==actual
    assert all((root/p).stat().st_size>0 for p in expected)


def case_insensitive(directory):
    probe = directory / 'CaseProbe'
    probe.write_text('probe')
    try:
        return (directory / 'caseprobe').exists()
    finally:
        probe.unlink()


def test_spelling_alias_cannot_bypass_secret_protected_or_design_rules(world):
    w = world; c = w.c; root = w.root
    engineer = c.roles['engineer']; parent = c.roles['orchestrator']
    whole = dict(id='x', write_roots=['.'], design_ref=None, ui_intent='none')
    # A path that does not exist yet has no listed name: deny-lists compare folded spellings.
    for value in ['.ENV', '.Env', 'KEY.PEM', 'nested/.ENV', '.Agent-Framework/state']:
        with pytest.raises(GateError, match='Sensitive'): c.check_path(engineer, value, root)
    # ".git" exists: its alias is caught by the listed-name check where the filesystem folds case.
    with pytest.raises(GateError, match='Sensitive|alias'): c.check_path(engineer, '.GIT/config', root)
    for value in ['.CLAUDE/agents/new.md', '.Mcp.json', 'claude.md', 'docs/AGENTS.MD', '.Claude']:
        with pytest.raises(GateError, match='Protected|alias'): c.check_path(parent, value, root, write=True, task=whole)
    with pytest.raises(GateError, match='UI contract|alias'): c.check_path(parent, 'UI/new.tsx', root, write=True, task=whole)
    assert c.check_path(engineer, 'src/code.py', root) == 'src/code.py'
    assert c.check_path(parent, 'src/New.py', root, write=True, task=whole) == 'src/New.py'
    (root / '.env').write_text('SECRET=fixture\n')
    if not case_insensitive(root):
        return
    # The same file under another spelling is an alias, for every scope rule.
    for value in ['.ENV', 'SRC/code.py', 'src/CODE.py', str(root / 'Src' / 'code.py')]:
        with pytest.raises(GateError, match='alias'): c.check_path(engineer, value, root)
    with pytest.raises(GateError): w.task('alias', write_roots=['SRC/code.py'])
    w.task(); w.approve('task', 't1'); w.execute(); c.bind('session', 'engineer', 't1', 'worker')
    denied = run_hook(c, w.event(tool='Read', tool_input={'file_path': str(root / '.ENV')}), 'governed')
    assert denied['hookSpecificOutput']['permissionDecision'] == 'deny'
    assert run_hook(c, w.event(tool='Read', tool_use_id='read-ok', tool_input={'file_path': 'src/code.py'}), 'governed') == {}


def test_unicode_normalization_alias_and_stored_form(world):
    import unicodedata
    w = world; c = w.c; root = w.root; engineer = c.roles['engineer']
    composed = unicodedata.normalize('NFC', 'src/résumé.py'); decomposed = unicodedata.normalize('NFD', composed)
    (root / composed).write_text('fixture\n')
    stored = next(p.name for p in (root / 'src').iterdir() if p.name.startswith('r') and p.name.endswith('sumé.py') or unicodedata.normalize('NFC', p.name) == 'résumé.py')
    # The name as listed is always accepted, whatever form the filesystem stores.
    assert c.check_path(engineer, 'src/' + stored, root) == 'src/' + stored
    # A normalization-insensitive filesystem may open the other form; it never unlocks a deny rule.
    secret = unicodedata.normalize('NFC', 'clé.pem')
    for form in ('NFC', 'NFD'):
        with pytest.raises(GateError, match='Sensitive'): c.check_path(engineer, unicodedata.normalize(form, secret), root)
    # Letters that only full case folding maps to ASCII are aliases too ("\u017f" is long s).
    for value in ['.EN\u1e7d'.replace('\u1e7d', 'V'), 'KEY.PE\u1e3e'.replace('\u1e3e', 'M'), 'docs/AGENT\u017f.md', '.mcp.j\u017fon']:
        with pytest.raises(GateError): c.check_path(c.roles['orchestrator'], value, root, write=True, task=dict(id='x', write_roots=['.'], design_ref=None, ui_intent='none'))


@pytest.mark.parametrize('value,valid', [
    ('2026-12-11T10:00:00+00:00', True), ('2026-12-11T10:00:00Z', True), ('2026-12-11T10:00:00.5Z', True),
    ('2026-12-11T10:00:00.123456789-03:30', True), ('not a time', False), ('2026-12-11', False),
    ('2026-12-11T10:00:00', False), ('2026-13-01T00:00:00Z', False), ('2026-12-11T10:00:00Z\n', False),
    ('2026-12-11 10:00:00Z', False), ('2026-12-11T10:00:00+0000', False), ('2026-12-11T24:00:00Z', False)])
def test_date_time_contract_is_enforced_without_optional_packages(world, value, valid):
    from contracts import parse_rfc3339
    body = rec('time-case', uri='https://example.invalid/reference', applicable_version='v1', verified_at=value,
               ttl_days=1, volatility='stable', digest='0' * 64, status='VERIFIED')
    approval = rec('approval-time', target_kind='task', target_id='t1', target_digest='0' * 64, domain='task', expires_at=value)
    if valid:
        validate('evidence', body); validate('approval', approval)
        assert parse_rfc3339(value).utcoffset() == dt.timedelta(0)
    else:
        for kind, record in (('evidence', body), ('approval', approval)):
            with pytest.raises(ValidationError): validate(kind, record)
        with pytest.raises(ValueError): parse_rfc3339(value)


def test_fractional_and_zulu_timestamps_gate_identically_on_every_python(world):
    w = world
    at = (now() - dt.timedelta(minutes=5)).replace(microsecond=0)
    w.evidence('zulu', at=at)
    path = w.tmp / 'short.txt'; path.write_text('reviewed synthetic evidence short')
    body = rec('short', uri='https://example.invalid/reference', applicable_version='v1',
               verified_at=at.strftime('%Y-%m-%dT%H:%M:%S') + '.5Z', ttl_days=30, volatility='dynamic',
               digest=file_digest(path), status='VERIFIED')
    w.put('evidence', body, 'owner', path)
    assert w.c.fresh('short')['id'] == 'short' and w.c.fresh('zulu')['id'] == 'zulu'


def test_trace_export_time_is_exact_nanoseconds():
    trace = dict(event='PreToolUse', at='2026-12-11T10:00:00.123457+00:00', outcome='PASS_THROUGH')
    record = otlp_logs([trace])['resourceLogs'][0]['scopeLogs'][0]['logRecords'][0]
    assert record['timeUnixNano'] == str(int(dt.datetime(2026, 12, 11, 10, tzinfo=dt.timezone.utc).timestamp()) * 10**9 + 123457000)


def test_record_ids_are_unique_in_the_store_itself(world):
    import sqlite3
    w = world; w.task()
    with pytest.raises(GateError, match='globally unique'):
        w.put('feedback', rec('t1', task_id='t1', severity='low', issue='duplicate id', regression_case='none', evidence=[]))
    with pytest.raises(sqlite3.IntegrityError):
        w.c.db.execute("INSERT INTO records VALUES('feedback','t1','{}','0',NULL)")


def test_one_version_source_for_package_modules_installer_and_documents():
    import re
    import delivery
    root = Path(__file__).resolve().parents[1]
    package = re.search(r'(?m)^version = "([^"]+)"$', (root / 'runtime/pyproject.toml').read_text())[1]
    assert VERSION == delivery.VERSION == package
    assert (root / 'README.md').read_text(encoding='utf-8').splitlines()[0].endswith('V' + package)
    assert (root / 'README.fa.md').read_text(encoding='utf-8').splitlines()[0].endswith('V' + package)
    assert ('## V' + package + ' ') in (root / 'CHANGELOG.md').read_text(encoding='utf-8')
    # The launchers read the package metadata; a literal release number would drift.
    for script in ('install.sh', 'scripts/bootstrap.sh', 'scripts/test-install.sh', 'scripts/check.sh'):
        assert not re.search(r'\b\d+\.\d+\.\d+\b', re.sub(r'(?m)#.*$|3\.1\d|3, 10', '', (root / script).read_text())), script
    # A runtime path in a guide must name the current release.
    for doc in [*(root / 'docs').glob('*.md'), root / 'README.md', root / 'README.fa.md']:
        for found in re.findall(r'agent-team-v5-(\d+\.\d+\.\d+)', doc.read_text(encoding='utf-8')):
            assert found == package, (doc.name, found)


def reference_validator(schema):
    """The same contract checked by an independent JSON Schema implementation."""
    from jsonschema import Draft202012Validator, FormatChecker, validators
    from contracts import parse_rfc3339
    formats = FormatChecker(formats=())
    formats.checks('date-time', raises=ValueError)(lambda value: not isinstance(value, str) or bool(parse_rfc3339(value)))
    exact = validators.extend(Draft202012Validator, type_checker=Draft202012Validator.TYPE_CHECKER.redefine('integer', lambda _, value: type(value) is int))
    exact.check_schema(schema)
    return exact(schema, format_checker=formats)


def valid_sample(schema):
    if 'anyOf' in schema: return valid_sample(schema['anyOf'][0])
    if 'enum' in schema: return schema['enum'][0]
    kind = schema['type']
    if kind == 'string':
        if 'format' in schema: return '2026-12-11T10:00:00+00:00'
        pattern = schema.get('pattern', '')
        return 'a' * 64 if '{64}' in pattern else 'a' * 128 if '{128}' in pattern else 'sample'
    if kind == 'integer': return schema.get('const', schema.get('minimum', 0))
    if kind == 'boolean': return True
    if kind == 'null': return None
    if kind == 'array':
        item = schema['items']
        wanted = max(1, schema.get('minItems', 0))
        return item['enum'][:wanted] if 'enum' in item else [valid_sample(item) + str(i) if i else valid_sample(item) for i in range(wanted)]
    return {name: valid_sample(item) for name, item in schema.get('properties', {}).items()}


def mutated(schema, value):
    """Yield variants of a valid value that probe every rule of its schema, at every depth."""
    for wrong in (None, True, False, 0, 1, -1, 1.0, 0.5, 2**53, 2**63, '', 'x', 'sample\n', 'a' * 64, 'A' * 64, 'a' * 63, 'a' * 65,
                  'a' * 20000, 'a' * 20001, '2026-12-11T10:00:00Z', '2026-12-11', '2026-12-11T24:00:00Z', 'date', [], ['x'], {}, {'x': 1}):
        yield wrong
    if 'anyOf' in schema:
        for option in schema['anyOf']:
            if isinstance(value, (dict, list)) or option.get('type') != 'null':
                yield from mutated(option, valid_sample(option))
        return
    if 'enum' in schema:
        yield from (*schema['enum'], schema['enum'][0].upper(), schema['enum'][0] + ' ')
        return
    kind = schema['type']
    if kind == 'integer':
        low, high = schema.get('minimum', 0), schema.get('maximum', 10)
        yield from (low - 1, low, low + 1, high - 1, high, high + 1, float(low), str(low))
    elif kind == 'string':
        yield from ('-' + value, value + '\n', value + ' ', value[:-1], value * 2, ' ', value.upper())
    elif kind == 'array':
        item = valid_sample(schema['items'])
        yield from ([], [item], [item, item], [item, valid_sample(schema['items'])], [item, None], [None], (item,))
        if isinstance(item, str): yield [item, item + '2']; yield [item, item.upper()]
        if isinstance(item, dict):
            other = {**item, next(iter(item)): 'other'}
            yield [item, other]; yield [item, dict(reversed(list(item.items())))]
        for variant in mutated(schema['items'], item): yield [variant]
    elif kind == 'object':
        properties = schema.get('properties', {})
        yield {**value, 'unexpected': 1}
        for name in properties:
            yield {k: v for k, v in value.items() if k != name}
            for variant in mutated(properties[name], value[name]): yield {**value, name: variant}


def test_contract_validator_agrees_with_independent_json_schema_implementation():
    pytest.importorskip('jsonschema')
    from jsonschema.exceptions import ValidationError as ReferenceError_
    from contracts import SCHEMAS, ENVELOPE
    compared = rejected = 0
    for kind, schema in {**SCHEMAS, 'envelope': ENVELOPE}.items():
        reference = reference_validator(schema)
        sample = valid_sample(schema)
        validate(kind, sample); reference.validate(sample)
        for value in mutated(schema, sample):
            try:
                reference.validate(value); expected = True
            except ReferenceError_:
                expected = False
            try:
                validate(kind, value); actual = True
            except ValidationError as exc:
                actual = False
                assert 'Contract violation at /' in str(exc)
            assert actual == expected, (kind, value)
            compared += 1; rejected += not expected
    # Every contract is probed in depth, and most probes are violations.
    assert compared > 5000 and compared / 2 < rejected < compared


def test_contract_errors_never_echo_values_and_unsupported_schema_rules_fail_at_import():
    import contracts
    with pytest.raises(ValidationError) as failure:
        validate('evidence', dict(valid_sample(contracts.SCHEMAS['evidence']), uri='SECRET-VALUE-DO-NOT-ECHO', digest='SECRET-DIGEST'))
    assert 'SECRET' not in str(failure.value) and '/digest' in str(failure.value)
    for unsupported in [{'type': 'string', 'minLength': 1, 'contentEncoding': 'base64'}, {'type': 'number'}, {'pattern': 'x'},
                        {'type': 'object', 'properties': {'a': {'type': 'null'}}}, {'type': 'array', 'uniqueItems': True},
                        {'type': 'string', 'format': 'email'}, {'enum': [1]}, {'type': 'object', 'properties': {}, 'additionalProperties': False, 'required': ['a']},
                        {'type': 'array', 'items': {'type': 'string', 'oneOf': []}}]:
        with pytest.raises(TypeError): contracts._audit(unsupported)


def test_context_size_budget_for_route_roles_skills_and_daily_workflows():
    """What every session or worker must read stays compact. Sizes are characters (about four per token).

    Raise a limit only with a reason: each one is context paid again in every session or dispatch.
    """
    import re
    root = Path(__file__).resolve().parents[1]
    size = lambda p: len(p.read_text(encoding='utf-8'))
    description = lambda p: len(re.search(r'(?m)^description: (.*)$', p.read_text(encoding='utf-8'))[1])
    agents = sorted((root / 'templates/agents').glob('*.md'))
    skills = sorted((root / 'templates/skills').glob('*/SKILL.md'))
    assert size(root / 'templates/routing.md') <= 4000                      # loaded in every session
    assert sum(map(description, agents)) <= 5000 and sum(map(description, skills)) <= 4500   # loaded in every session
    for p in agents + skills:
        assert description(p) <= 450, p
    for p in agents:
        assert size(p) <= 4500, p                                           # paid at every dispatch of the role
    for p in skills:
        assert size(p) <= 6500, p                                           # paid when the skill loads
    for name in ('feature', 'bugfix', 'redesign', 'review', 'evaluate'):
        assert size(root / 'prompts/workflows' / (name + '.md')) <= 3000, name   # one per task


def test_independent_reviewers_are_read_only_by_tool_list():
    import re
    root = Path(__file__).resolve().parents[1]
    for name in ('code-reviewer', 'security-reliability-lead'):
        front = (root / 'templates/agents' / (name + '.md')).read_text(encoding='utf-8').split('\n---\n')[0]
        tools = {t.strip() for t in re.search(r'(?m)^tools: (.*)$', front)[1].split(',')}
        assert tools and not tools & {'Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash', 'PowerShell', 'Agent', 'Task', 'Workflow'}, name


def test_cli_reports_contract_location_without_the_value(world, capsys, tmp_path):
    import agentctl
    record = tmp_path / 'evidence.json'
    record.write_text(json.dumps(rec('e-cli', uri='SECRET-URI-DO-NOT-ECHO', applicable_version='v1', verified_at='yesterday',
                                     ttl_days=1, volatility='stable', digest='0' * 64, status='VERIFIED')))
    assert agentctl.main(['validate', 'evidence', str(record)]) == 2
    message = capsys.readouterr().err
    assert 'BLOCKED: Contract violation at /verified_at: format date-time' in message and 'SECRET' not in message and 'yesterday' not in message
    record.write_text('{"version": 1, "version": 1}')
    assert agentctl.main(['validate', 'evidence', str(record)]) == 2
    assert 'BLOCKED: Duplicate JSON key' in capsys.readouterr().err
