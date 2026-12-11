"""Deterministic planner, installation, privacy and native workflow contract tests.

No Claude, MCP, network, production fixture or signed qualification is invoked.
"""
import copy
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))
import delivery as d


@pytest.fixture
def project(tmp_path, monkeypatch):
    root = tmp_path / 'project with spaces'
    root.mkdir()
    subprocess.run(['git', 'init', '-q', str(root)], check=True)
    home = tmp_path / 'home'
    home.mkdir()
    monkeypatch.setenv('HOME', str(home))
    return root


def policy(mode='lightweight', impacts=(), native=False):
    return dict(schema=1, mode=mode, governed_impacts=list(impacts), native_local_build=native)


def writer(role='backend-lead', paths=('app/Auth', 'tests/Auth'), resources=('test-db:auth',)):
    return dict(role=role, paths=list(paths), resources=list(resources))


def spec(**changes):
    return dict(dict(level='local', impacts=['backend', 'security', 'finance'],
                     available_roles=sorted(d.ROLES), architecture_fit='existing',
                     writers=[writer()], brief_ref='stepup@actual-base'), **changes)


def stages(plan):
    return {s['id']: s for s in plan['stages']}


def used(plan):
    return {t['role'] for s in plan['stages'] for t in s['tasks']}


def test_local_sensitive_change_keeps_security_not_adr_or_unrelated_roles():
    p = d.make_plan(spec(), policy())
    assert p['level'] == 'local'
    assert p['risks'] == ['finance', 'security']
    assert not p['blocked']
    assert list(stages(p)) == ['decision', 'build', 'validate', 'review']
    assert used(p) == {'backend-lead', 'security-reliability-lead', 'code-reviewer'}
    assert stages(p)['build']['executor'] == 'parent'
    assert p['authorization'] == 'NONE' and p['qualification'] == 'NOT_ESTABLISHED'
    assert stages(p)['review']['depends_on'] == ['validate']
    assert stages(p)['validate']['executor'] == 'parent-checks'
    assert 'Unrun required checks block integration' in p['validation']['report']


def test_trivial_parent_direct_vs_sensitive_escalation():
    p = d.make_plan(spec(level='trivial', impacts=[], writers=[]), policy())
    assert p['direct_parent_build'] and not p['stages'] and not p['blocked']
    p = d.make_plan(spec(level='trivial'), policy())
    assert p['level'] == 'local' and not p['direct_parent_build']
    assert 'security-reliability-lead' in used(p)


def test_local_unanswered_product_routes_named_fallback():
    p = d.make_plan(spec(product_questions=True), policy())
    assert stages(p)['product']['tasks'][0]['role'] == 'product-manager'
    assert 'named subagent' in stages(p)['product']['tasks'][0]['action']
    assert stages(p)['decision']['depends_on'] == ['product']


@pytest.mark.parametrize('level,fit,impacts,architect', [
    ('local', 'existing', ['backend'], False),
    ('local', 'unknown', ['backend'], True),
    ('feature', 'existing', ['backend'], True),
    ('local', 'changed', ['architecture', 'backend'], True),
    ('greenfield', 'existing', ['backend'], True),
])
def test_architecture_fit_and_routing(level, fit, impacts, architect):
    p = d.make_plan(spec(level=level, architecture_fit=fit, impacts=impacts), policy())
    assert ('senior-software-architect' in used(p)) == architect
    if architect:
        assert 'Do not edit any ADR' in next(t['action'] for t in stages(p)['decision']['tasks'] if t['role']=='senior-software-architect')
    if fit == 'changed':
        assert p['level'] == 'architecture'


def test_data_and_design_branches_do_not_wait_for_unrelated_work():
    p = d.make_plan(spec(level='feature', impacts=['product','database','ui','copy','backend','frontend'],
                         layout_brief=True, writers=[writer(),writer('frontend-lead',('web/src',),('web-fixture',))]), policy())
    s = stages(p)
    assert 'dba-lead' in used(p)
    assert s['data']['depends_on'] == ['product','decision']
    assert s['design-brief']['depends_on'] == ['product','decision']
    assert 'data' not in s['content']['depends_on']
    assert 'design-brief' in s['content']['depends_on']
    assert 'content' in s['design']['depends_on']
    assert set(s['engineering']['depends_on']) == {'data','design'}
    assert len(s['build']['tasks']) == 2
    assert p['scheduling']['max_parallel_workers'] == 2


def test_known_slots_skip_extra_design_brief():
    p = d.make_plan(spec(impacts=['copy','ui','frontend'],writers=[writer('frontend-lead',('web/src',),())]), policy())
    assert 'design-brief' not in stages(p)
    assert stages(p)['design']['depends_on'] == ['content']


def test_domain_reference_write_can_be_explicit_and_narrow():
    p = d.make_plan(spec(impacts=['copy'],writers=[writer('content-lead',('docs/voice-and-tone.md',),())]), policy())
    assert not p['blocked']
    assert stages(p)['build']['tasks'][0]['scope']['paths'] == ['docs/voice-and-tone.md']
    assert stages(p)['build']['executor'] == 'parent'


@pytest.mark.parametrize('p,impacts,native', [
    (policy('governed',native=True), ['backend'], False),
    (policy(impacts=['backend'],native=True), ['backend'], False),
    (policy(native=True), ['security','backend'], False),
    (policy(native=True), ['database','backend'], False),
    (policy(native=True), ['ui','frontend'], False),
    (policy(), ['backend'], False),
    (policy(native=True), ['backend'], True),
])
def test_native_build_is_opt_in_and_never_risky(p, impacts, native):
    plan=d.make_plan(spec(impacts=impacts,replay_safe=True),p)
    assert (stages(plan)['build']['executor']=='native-local') == native
    if p['mode']=='governed' or 'backend' in p['governed_impacts']:
        assert plan['required_mode']=='governed'


def test_uncertain_missing_roles_and_external_effects_block():
    p=d.make_plan(spec(available_roles=['backend-lead'],unknown_impact=True, impacts=['backend','security','external']),policy(native=True))
    assert set(p['missing_roles'])=={'software-engineer-lead','security-reliability-lead','code-reviewer'}
    assert len(p['blocked']) == 3
    assert stages(p)['build']['executor']=='parent'


def test_evaluation_separate_and_review_read_only():
    e=d.make_plan(spec(intent='evaluate',writers=[]),policy())
    assert e['blocked'] and not e['stages']
    p=d.make_plan(spec(intent='review',writers=[]),policy())
    assert list(stages(p))==['review']
    assert stages(p)['review']['executor']=='read-only'
    with pytest.raises(d.DeliveryError):
        d.make_plan(spec(intent='review'),policy())


@pytest.mark.parametrize('bad', ['../x','/etc/passwd','app/../x','app//x','app/*','.claude/settings.json','CLAUDE.md','app/.env','app/secret.key','app\\x','app\nx','.'])
def test_unsafe_scope_rejected(project,bad):
    with pytest.raises(d.DeliveryError):
        d.make_plan(spec(writers=[writer(paths=(bad,))]),policy(),project)


def test_scope_conflicts_and_symlinks(project):
    for w in [writer('frontend-lead',('app/Auth/inside',),()),writer('frontend-lead',('web',),('test-db:auth',))]:
        with pytest.raises(d.DeliveryError):
            d.make_plan(spec(writers=[writer(),w]),policy(),project)
    (project/'escape').symlink_to(project.parent,target_is_directory=True)
    with pytest.raises(d.DeliveryError):
        d.make_plan(spec(writers=[writer(paths=('escape/x',))]),policy(),project)
    p=d.make_plan(spec(writers=[writer(),writer('frontend-lead',('web',),('web-test',))]),policy(),project)
    assert len(stages(p)['build']['tasks'])==2


def test_invalid_types_and_plan_id_stability():
    for x in [spec(replay_safe=1),spec(impacts=['backend','backend']),spec(architecture_fit='changed'),spec(level='unknown'),spec(available_roles=['fake']),spec(writers=[writer(),writer()]),spec(layout_brief=True)]:
        with pytest.raises(d.DeliveryError): d.make_plan(x,policy())
    with pytest.raises(d.DeliveryError): d.make_plan(spec(),dict(policy(),schema=True))
    p=d.make_plan(spec(),policy())
    assert p==d.make_plan(spec(),policy())
    assert p['plan_id']!=d.make_plan(spec(brief_ref='different-base'),policy())['plan_id']
    assert p['plan_id']!=d.make_plan(spec(),policy('governed'))['plan_id']


def setup(project, p=None):
    return d.setup(project,p or policy(),ROOT/'templates/workflows/team-delivery.js')


def test_setup_merges_preserves_permissions_idempotently(project):
    (project/'.claude').mkdir()
    before={'permissions':{'deny':['Read(.env)']},'hooks':{'SessionStart':[{'hooks':[{'type':'command','command':'existing'}]}]}}
    d.atomic_json(project/d.SETTINGS,before)
    result=setup(project)
    after=d.read_json(project/d.SETTINGS)
    assert after['permissions']==before['permissions']
    assert after['hooks']['SessionStart'][0]==before['hooks']['SessionStart'][0]
    assert result['activity']=='CONFIGURED_NOT_VERIFIED'
    assert result['authorization']=='NONE'
    assert (project/'.claude/workflows/team-delivery.js').read_bytes()==(ROOT/'templates/workflows/team-delivery.js').read_bytes()
    setup(project)
    assert d.read_json(project/d.SETTINGS)==after
    assert not d.activity_path(project).exists()
    assert d.load_policy(project)==policy()
    assert after['hooks']['PostToolUse'][0]['hooks'][0]['async'] is True
    assert 'Read' not in after['hooks']['PostToolUse'][0]['matcher']


def test_no_downgrade_and_existing_settings_preserved(project):
    (project/'.claude').mkdir()
    before={'hooks':{'PreToolUse':[{'hooks':[{'type':'command','command':'/usr/bin/python -I -m agentctl --state /external hook --mode governed'}]}]},'permissions':{'deny':['Edit']}}
    d.atomic_json(project/'.claude/settings.json',before)
    with pytest.raises(d.DeliveryError,match='governed'):
        setup(project)
    assert not (project/d.CONFIG).exists()
    setup(project,policy('governed'))
    assert d.read_json(project/'.claude/settings.json')==before
    with pytest.raises(d.DeliveryError): setup(project,policy())


def test_conflicting_native_script_and_old_hook_not_overwritten(project):
    dest=project/'.claude/workflows/team-delivery.js'
    dest.parent.mkdir(parents=True)
    dest.write_text('custom script')
    with pytest.raises(d.DeliveryError): setup(project)
    assert dest.read_text()=='custom script' and not (project/d.CONFIG).exists()
    dest.unlink()
    old={'hooks':{'SessionStart':[{'hooks':[{'type':'command','command':'/old/python -I -m delivery hook --project /old'}]}]}}
    d.atomic_json(project/d.SETTINGS,old)
    with pytest.raises(d.DeliveryError): setup(project)
    assert d.read_json(project/d.SETTINGS)==old and not (project/d.CONFIG).exists()


def test_symlink_settings_and_workflow_rejected(project):
    (project/'.claude').mkdir()
    outside=project.parent/'outside'
    outside.write_text('{}')
    (project/d.SETTINGS).symlink_to(outside)
    with pytest.raises(d.DeliveryError): setup(project)
    assert outside.read_text()=='{}'
    (project/d.SETTINGS).unlink()
    (project/'.claude/workflows').symlink_to(project.parent,target_is_directory=True)
    with pytest.raises(d.DeliveryError): setup(project)


def event(project,name,**extra):
    return dict(dict(hook_event_name=name,cwd=str(project),session_id='RAW-SESSION-SECRET',agent_id='RAW-WORKER-SECRET',agent_type='backend-lead',transcript_path='/private/transcript',tool_input={'password':'NEVER-PERSIST'},tool_response='NEVER-PERSIST',last_assistant_message='NEVER-PERSIST'),**extra)


def test_sparse_observation_and_progress_no_raw_content(project):
    assert d.summary(project)['status']=='NO_EVENTS_OBSERVED'
    d.observe(project,event(project,'SubagentStart'))
    d.observe(project,event(project,'TaskCreated',task_id='secret-task-id',task_subject='NEVER-PERSIST'))
    d.observe(project,event(project,'PreToolUse',tool_name='Agent',tool_use_id='dispatch'))
    d.observe(project,event(project,'PostToolUse',tool_name='Read',tool_use_id='read'))
    twice=event(project,'PostToolUse',tool_name='Bash',tool_use_id='secret-call-id',duration_ms=13)
    d.observe(project,twice); d.observe(project,twice)
    d.observe(project,event(project,'PostToolUseFailure',tool_name='Bash',tool_use_id='failure',duration_ms=25,error='NEVER-PERSIST'))
    d.observe(project,event(project,'PostToolUse',tool_name='SubagentHandback',tool_use_id='handback'))
    m=d.summary(project)
    assert m['worker_ids_without_observed_stop']==1
    assert m['recent_workers'][0]['state']=='STOP_NOT_OBSERVED'
    assert m['recent_workers'][0]['observed_tool_returns']==2
    assert m['events']['PostToolUse']==2 and m['handback_tool_returns']==1
    assert m['tool_duration_ms_sum']==38
    assert m['tokens'] is None and m['cost'] is None
    assert m['status']=='OBSERVED_NOT_GOVERNED'
    d.observe(project,event(project,'SubagentStop'))
    m=d.summary(project,'RAW-SESSION-SECRET')
    assert m['worker_ids_without_observed_stop']==0
    assert m['recent_workers'][0]['observed_span_seconds']>=0
    assert d.summary(project,'other-session')['status']=='NO_EVENTS_OBSERVED'
    for f in d.activity_path(project).iterdir():
        data=f.read_bytes()
        for secret in [b'RAW-SESSION-SECRET',b'RAW-WORKER-SECRET',b'NEVER-PERSIST',b'secret-task-id',b'secret-call-id',b'/private/transcript']:
            assert secret not in data


def test_observer_unknown_role_invalid_cwd_missing_session(project):
    d.observe(project,event(project,'SubagentStop',agent_type='private-unknown-agent'))
    assert d.summary(project)['recent_workers'][0]['role']=='other'
    with pytest.raises(d.DeliveryError): d.observe(project,event(project,'SubagentStart',cwd=str(project.parent)))
    with pytest.raises(d.DeliveryError): d.observe(project,event(project,'SubagentStart',session_id=None))
    with pytest.raises(d.DeliveryError): d.summary(project,'')


def test_private_observation_rejects_linked_database(project):
    d.observe(project,event(project,'SubagentStart'))
    database=d.activity_path(project)/'events.sqlite3'
    linked=project.parent/'linked.sqlite3'
    linked.hardlink_to(database)
    with pytest.raises(d.DeliveryError): d.summary(project)
    linked.unlink()
    assert d.summary(project)['distinct_workers_started']==1


# Execute the actual saved native body with mock versions of Claude's script API.
# This is a deterministic contract test, not a live workflow or permission test.
NODE=shutil.which('node')


def native(plan, stage, **kw):
    if NODE is None:
        pytest.skip('Node required for offline native workflow test')
    completed=[{'plan_id':plan['plan_id'],'stage':s['id'],'status':'COMPLETE'} for s in plan['stages'] if s['id']!=stage]
    args=dict(dict(plan=plan,stage=stage,context='actual test brief',completed=completed,native_permissions_verified=True,
                   candidate='exact-candidate',approved_scope='owner scope',reconciled=True,disjoint_resources_verified=True),**kw)
    js=(ROOT/'templates/workflows/team-delivery.js').read_text()
    body=js[js.index('\n\n// Native'):]
    runner='''const input=JSON.parse(require('fs').readFileSync(0,'utf8'));
const seen=[]; let active=0, maxActive=0;
const agent=async (prompt,opts)=>{seen.push({role:opts.agentType,prompt});active++;maxActive=Math.max(maxActive,active);await Promise.resolve();active--;if(input.result==='null')return null;if(input.result==='throw')throw Error('fixture');return {status:input.result||'ok',summary:'fixture',artifacts:[],questions:input.questions?['owner?']:[]}};
const parallel=xs=>Promise.all(xs.map(f=>f()));const phase=()=>{};
(async()=>{const fn=new (Object.getPrototypeOf(async function(){}).constructor)('args','agent','parallel','phase',input.body);const result=await fn(input.args,agent,parallel,phase);process.stdout.write(JSON.stringify({result,seen,maxActive}));})().catch(e=>{console.error(e);process.exitCode=1});'''
    raw=subprocess.run([NODE,'-e',runner],input=json.dumps({'body':body,'args':args,'result':kw.get('mock_result'),'questions':kw.get('questions')}),text=True,capture_output=True,check=True,timeout=10)
    return json.loads(raw.stdout)


def test_native_uses_named_roles_and_limits_parallel():
    p=d.make_plan(spec(level='feature',impacts=['backend','security','finance','business','platform']),policy())
    r=native(p,'decision')
    assert r['result']['status']=='COMPLETE'
    assert r['maxActive']==2
    assert [x['role'] for x in r['seen']]==[t['role'] for t in stages(p)['decision']['tasks']]
    assert all('READ ONLY' in x['prompt'] for x in r['seen'])
    assert r['result']['authorization']=='NONE'


def test_native_dependency_dag_and_scope_gate():
    p=d.make_plan(spec(level='feature',impacts=['backend','database','ui','copy'],layout_brief=True),policy())
    completed=[{'plan_id':p['plan_id'],'stage':s,'status':'COMPLETE'} for s in ['decision','design-brief']]
    assert native(p,'content',completed=completed)['result']['status']=='COMPLETE'
    r=native(p,'design',completed=completed)
    assert r['result']['status']=='BLOCKED' and not r['seen']
    r=native(p,'review',candidate='')
    assert r['result']['status']=='BLOCKED' and not r['seen']
    r=native(p,'build')
    assert r['result']['status']=='BLOCKED' and not r['seen']


@pytest.mark.parametrize('outcome',['null','throw','findings','blocked'])
def test_native_stops_on_failed_or_unresolved_result(outcome):
    p=d.make_plan(spec(),policy())
    r=native(p,'decision',mock_result=outcome)
    assert r['result']['status']=='NEEDS_PARENT'
    assert len(r['seen'])==1


def test_native_questions_and_unverified_permissions_stop():
    p=d.make_plan(spec(),policy())
    assert native(p,'decision',questions=True)['result']['status']=='NEEDS_PARENT'
    r=native(p,'decision',native_permissions_verified=False)
    assert r['result']['status']=='BLOCKED' and not r['seen']


def test_native_rejects_risk_replay_and_resource_overlap():
    p=d.make_plan(spec(impacts=['backend'],replay_safe=True,writers=[writer(),writer('frontend-lead',('web',),('web-test',))]),policy(native=True))
    assert native(p,'build')['result']['status']=='COMPLETE'
    for kw in [dict(reconciled=False),dict(disjoint_resources_verified=False),dict(approved_scope='')]:
        r=native(p,'build',**kw)
        assert r['result']['status']=='BLOCKED' and not r['seen']
    overlap=copy.deepcopy(p)
    stages(overlap)['build']['tasks'][1]['scope']['paths']=['app/Auth/nested']
    assert native(overlap,'build')['result']['status']=='BLOCKED'
    risk=copy.deepcopy(p);risk['impacts'].append('finance')
    assert native(risk,'build')['result']['status']=='BLOCKED'
    governed=copy.deepcopy(p);governed['required_mode']='governed'
    assert native(governed,'build')['result']['status']=='BLOCKED'


def test_unknown_fit_blocks_mutation_and_trivial_writer_gets_review():
    p=d.make_plan(spec(impacts=['backend'],architecture_fit='unknown',replay_safe=True),policy(native=True))
    assert p['blocked'] and 'Architecture fit unknown' in p['blocked'][0]
    assert stages(p)['build']['executor']=='parent'
    p=d.make_plan(spec(level='trivial',impacts=[]),policy())
    assert p['level']=='local' and 'validate' in stages(p) and 'review' in stages(p)


def test_status_does_not_claim_configured_when_hooks_disabled(project,capsys):
    setup(project)
    current=d.read_json(project/d.SETTINGS);current['disableAllHooks']=True
    d.atomic_json(project/d.SETTINGS,current)
    assert d.main(['status','--project',str(project)])==0
    result=json.loads(capsys.readouterr().out)
    assert result['configuration']=='INCOMPLETE' and result['local_hooks_disabled'] is True


@pytest.mark.parametrize('bad', ['.CLAUDE/settings.json', '.Git/hooks', 'Claude.md', 'docs/AGENTS.MD', 'app/.ENV', 'app/.Env.local', 'app/SECRET.KEY', 'certs/server.PEM', '.MCP.JSON'])
def test_scope_spelling_alias_rejected(project, bad):
    with pytest.raises(d.DeliveryError):
        d.make_plan(spec(writers=[writer(paths=(bad,))]), policy(), project)


def test_scope_overlap_ignores_spelling(project):
    with pytest.raises(d.DeliveryError, match='Overlapping'):
        d.make_plan(spec(writers=[writer(), writer('frontend-lead', ('APP/auth/inside',), ())]), policy(), project)
    with pytest.raises(d.DeliveryError, match='Duplicate'):
        d.make_plan(spec(writers=[writer(paths=('app/Auth', 'App/auth'))]), policy(), project)
    p = d.make_plan(spec(impacts=['backend'], replay_safe=True, writers=[writer(), writer('frontend-lead', ('web',), ('web-test',))]), policy(native=True))
    aliased = copy.deepcopy(p); stages(aliased)['build']['tasks'][1]['scope']['paths'] = ['APP/AUTH/nested']
    assert native(aliased, 'build')['result']['status'] == 'BLOCKED'
    # The workflow folds as strongly as the planner, including letters only full case folding maps ("\u017f").
    for alias in ('.CLAUDE/x', 'app/.ENV', 'Claude.md', 'keys/a.PEM', 'docs/AGENT\u017f.md', '.mcp.j\u017fon', 'app/.env.\u017fecret'):
        hidden = copy.deepcopy(p); stages(hidden)['build']['tasks'][0]['scope']['paths'] = [alias]
        assert native(hidden, 'build')['result']['status'] == 'BLOCKED', alias
        with pytest.raises(d.DeliveryError): d.make_plan(spec(writers=[writer(paths=(alias,))]), policy(), project)


def earlier_runtime(project, python='/earlier/venv/bin/python'):
    """Settings as an earlier release's setup left them: same checkout, another interpreter."""
    fragment = json.loads(json.dumps(d.hooks(project)).replace(json.dumps(sys.executable)[1:-1], python))
    assert python in json.dumps(fragment)
    return fragment


def test_upgrade_replaces_only_generated_entries_and_workflow(project):
    (project / '.claude/workflows').mkdir(parents=True)
    other = {'type': 'command', 'command': 'project-linter --check'}
    old = earlier_runtime(project)
    old['hooks']['SessionStart'][0]['hooks'].append(other)                    # shares a group with ours
    old['hooks']['Stop'] = [{'hooks': [dict(other)]}]                           # an unrelated event
    old['permissions'] = {'deny': ['Read(.env)']}
    d.atomic_json(project / d.SETTINGS, old)
    d.atomic_json(project / d.CONFIG, policy())
    (project / d.WORKFLOW).write_text('export const meta = {name: "team-delivery"}\n// earlier release\n')
    before = (project / d.SETTINGS).read_bytes(), (project / d.WORKFLOW).read_bytes()
    # Without the explicit flag nothing is written, and the message names the flag.
    with pytest.raises(d.DeliveryError, match='--upgrade'): setup(project)
    assert before == ((project / d.SETTINGS).read_bytes(), (project / d.WORKFLOW).read_bytes())
    assert d.main(['status', '--project', str(project)]) == 0
    result = d.setup(project, policy(), ROOT / 'templates/workflows/team-delivery.js', upgrade=True)
    after = d.read_json(project / d.SETTINGS)
    assert result['replaced_hook_entries'] == len(d.EVENTS) and len(result['replaced_workflow_sha256']) == 64
    assert '/earlier/venv' not in json.dumps(after)
    assert after['permissions'] == old['permissions'] and after['hooks']['Stop'] == old['hooks']['Stop']
    assert {'hooks': [other]} in after['hooks']['SessionStart']
    for name, groups in d.hooks(project)['hooks'].items():
        assert [g for g in after['hooks'][name] if g in groups] == groups
        assert sum('delivery hook' in h.get('command', '') for g in after['hooks'][name] for h in g['hooks']) == 1
    assert (project / d.WORKFLOW).read_bytes() == (ROOT / 'templates/workflows/team-delivery.js').read_bytes()
    # Repeating it changes nothing.
    again = d.setup(project, policy(), ROOT / 'templates/workflows/team-delivery.js', upgrade=True)
    assert again['replaced_hook_entries'] == 0 and again['replaced_workflow_sha256'] is None
    assert d.read_json(project / d.SETTINGS) == after


def test_upgrade_never_replaces_other_checkout_custom_or_policy(project):
    (project / '.claude').mkdir()
    for command in ['/earlier/python -I -m delivery hook --project /another/checkout',
                    '/earlier/python -I -m delivery hook --project ' + d.shlex.quote(str(project)) + ' && curl example.invalid',
                    'sh -c "/earlier/python -I -m delivery hook --project x"']:
        custom = {'hooks': {'SessionStart': [{'hooks': [{'type': 'command', 'command': command}]}]}}
        d.atomic_json(project / d.SETTINGS, custom)
        with pytest.raises(d.DeliveryError):
            d.setup(project, policy(), ROOT / 'templates/workflows/team-delivery.js', upgrade=True)
        assert d.read_json(project / d.SETTINGS) == custom and not (project / d.CONFIG).exists()
        # Status does not promise an upgrade that setup refuses.
        d.atomic_json(project / d.CONFIG, policy())
        stale, custom_entries = d.stale_hooks(custom, project)
        assert (stale, custom_entries) == (0, 1)
        (project / d.CONFIG).unlink()
    for interpreter in ('python', 'bin/python3', '/usr/bin/env', '/opt/tool/runner'):
        assert not d.generated_hook(interpreter + ' -I -m delivery hook --project ' + d.shlex.quote(str(project)), project)
    assert d.generated_hook('/earlier/venv/bin/python3.12 -I -m delivery hook --project ' + d.shlex.quote(str(project)), project)
    (project / d.SETTINGS).unlink()
    setup(project)
    with pytest.raises(d.DeliveryError, match='policy differs'):
        d.setup(project, policy('governed'), ROOT / 'templates/workflows/team-delivery.js', upgrade=True)
    assert d.load_policy(project) == policy()


def test_status_reports_an_earlier_runtime_as_upgrade_required(project, capsys):
    (project / '.claude').mkdir()
    d.atomic_json(project / d.SETTINGS, earlier_runtime(project))
    d.atomic_json(project / d.CONFIG, policy())
    assert d.main(['status', '--project', str(project)]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result['configuration'] == 'UPGRADE_REQUIRED' and result['stale_hook_entries'] == len(d.EVENTS) and result['custom_hook_entries'] == 0
    assert '--upgrade' in result['next_step'] and result['runtime'] == d.VERSION
    assert d.main(['setup', '--project', str(project), '--mode', 'lightweight', '--upgrade',
                   '--workflow-source', str(ROOT / 'templates/workflows/team-delivery.js')]) == 0
    capsys.readouterr()
    assert d.main(['status', '--project', str(project)]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result['configuration'] == 'CONFIGURED_NOT_VERIFIED' and result['stale_hook_entries'] == 0 and result['next_step'] is None


@pytest.mark.parametrize('payload', [b'[' * 200000, b'\xff\xfe not json', b'{"hook_event_name": "SessionStart"}', b'null', b'{"hook_event_name": {"a": 1}, "cwd": 5}', b''])
def test_observer_hook_never_fails_the_session(project, monkeypatch, capsys, payload):
    import io
    monkeypatch.setattr(sys, 'stdin', type('In', (), {'buffer': io.BytesIO(payload)})())
    assert d.main(['hook', '--project', str(project)]) == 0
    captured = capsys.readouterr()
    assert captured.out == '' and 'Traceback' not in captured.err
    monkeypatch.setattr(sys, 'stdin', type('In', (), {'buffer': io.BytesIO(payload)})())
    assert d.main(['plan', '--project', str(project)]) == 2
    assert 'Traceback' not in capsys.readouterr().err


def test_status_sends_a_moved_checkout_entry_to_a_manual_edit(project, capsys):
    (project / '.claude').mkdir()
    moved = json.loads(json.dumps(earlier_runtime(project)).replace(json.dumps(str(project))[1:-1], '/previous/location'))
    assert '/previous/location' in json.dumps(moved)
    d.atomic_json(project / d.SETTINGS, moved)
    d.atomic_json(project / d.CONFIG, policy())
    assert d.main(['status', '--project', str(project)]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result['configuration'] == 'INCOMPLETE' and result['stale_hook_entries'] == 0 and result['custom_hook_entries'] == len(d.EVENTS)
    assert 'by hand' in result['next_step'] and '--upgrade' not in result['next_step']
