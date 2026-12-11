export const meta = {
  name: 'team-delivery',
  description: 'Run one reviewed stage of the installed team delivery plan',
  whenToUse: 'Repeatable multi-role decision, content, design, local build or independent review; never bypass approvals'
}

// Native Claude Code Workflow body. No imports, filesystem, network or dynamic
// code generation. Parent supplies the actual agent-delivery plan and handoffs.
// A stage is deliberately a separate run: native workflows cannot ask the owner
// a question or establish a trusted approval mid-script. Runtime retries exist.
const a = args
const fail = reason => ({status: 'BLOCKED', reason, results: []})
const roles = new Set(['product-manager', 'business-development-lead', 'senior-software-architect',
  'dba-lead', 'design-lead', 'content-lead', 'software-engineer-lead', 'backend-lead', 'frontend-lead',
  'mobile-lead', 'platform-devops-lead', 'security-reliability-lead', 'qa-lead', 'code-reviewer'])
if (!a || typeof a !== 'object' || !a.plan || a.plan.schema !== 1 ||
    !Array.isArray(a.plan.stages) || typeof a.stage !== 'string' ||
    typeof a.context !== 'string' || !a.context.trim() || a.context.length > 24000 ||
    typeof a.plan.plan_id !== 'string' || !/^[a-f0-9]{64}$/.test(a.plan.plan_id)) {
  return fail('Supply the reviewed planner output, one stage and a compact actual task brief.')
}
const plan = a.plan
if (plan.authorization !== 'NONE' || !['lightweight', 'governed'].includes(plan.required_mode) ||
    !Array.isArray(plan.blocked) || !Array.isArray(plan.missing_roles) ||
    !Array.isArray(plan.impacts) || !Array.isArray(plan.risks)) return fail('Invalid planner output.')
if (plan.stages.some(s => !s || typeof s.id !== 'string')) return fail('Invalid planner stages.')
const matches = plan.stages.filter(s => s.id === a.stage)
if (matches.length !== 1) return fail('Stage is not in this plan.')
const stage = matches[0]
if (!Array.isArray(stage.tasks) || stage.tasks.length < 1 || stage.tasks.length > 8 ||
    !Array.isArray(stage.depends_on) || !stage.tasks.every(t => t && roles.has(t.role) && typeof t.action === 'string')) {
  return fail('Invalid stage tasks.')
}
const earlier = Array.isArray(a.completed) ? a.completed : []
// Resolve only actual prerequisites (including transitive prerequisites), not
// every earlier row. Parent still validates each result and real approval.
const earlierStages = plan.stages.slice(0, plan.stages.indexOf(stage))
const predecessors = new Set()
const addDeps = node => {
  if (!Array.isArray(node.depends_on)) return false
  for (const id of node.depends_on) {
    const matches = earlierStages.filter(s => s.id === id)
    if (matches.length !== 1 || plan.stages.indexOf(matches[0]) >= plan.stages.indexOf(node)) return false
    if (!predecessors.has(id)) {
      predecessors.add(id)
      if (!addDeps(matches[0])) return false
    }
  }
  return true
}
if (!addDeps(stage)) return fail('Invalid dependency graph.')
if (![...predecessors].every(id => earlier.some(x => x && x.plan_id === plan.plan_id && x.stage === id && x.status === 'COMPLETE'))) {
  return fail('An earlier phase is missing or unresolved. Return to the parent.')
}
if (stage.tasks.some(t => plan.missing_roles.includes(t.role))) return fail('A required installed role is missing.')
const build = stage.id === 'build'
if (build) {
  // These are safety checks for an advisory script, NOT a permission grant.
  // Native permissions/verified isolation and the parent's actual owner scope are
  // mandatory. High-risk, governed or uncertain effects never use this path.
  if (stage.executor !== 'native-local' || plan.required_mode !== 'lightweight' ||
      plan.blocked.length || plan.missing_roles.length || plan.risks.length ||
      !['local', 'feature', 'trivial'].includes(plan.level) ||
      plan.impacts.some(x => ['security', 'finance', 'privacy', 'database', 'availability', 'external', 'integration', 'architecture', 'ui', 'copy', 'business', 'platform'].includes(x)) ||
      typeof a.approved_scope !== 'string' || !a.approved_scope.trim() ||
      a.native_permissions_verified !== true || a.reconciled !== true ||
      stage.tasks.length > 2) return fail('Build requires parent dispatch or explicit approved, replay-safe local scope and verified permissions.')
  const allowedWriters = new Set(['software-engineer-lead', 'backend-lead', 'frontend-lead', 'mobile-lead'])
  // Compare folded names: a case-insensitive filesystem opens ".CLAUDE" as ".claude".
  // Upper then lower also folds letters such as "ſ" and "ß", like the planner's casefold.
  const fold = x => x.normalize('NFC').toUpperCase().toLowerCase().normalize('NFC')
  const validPath = p => typeof p === 'string' && p.length > 0 && p.length <= 512 &&
    !/[\\\x00\n\r*?\[\]]/.test(p) && p.split('/').map(fold).every(x => x && x !== '.' && x !== '..' &&
      !['.git', '.claude', '.agent-framework', '.mcp.json', 'claude.md', 'agents.md', '.env'].includes(x) &&
      !x.startsWith('.env.') && !x.endsWith('.pem') && !x.endsWith('.key'))
  if (!stage.tasks.every(t => allowedWriters.has(t.role) && t.scope && t.scope.role === t.role &&
      Array.isArray(t.scope.paths) && t.scope.paths.length && t.scope.paths.every(validPath) &&
      Array.isArray(t.scope.resources) && t.scope.resources.every(r => typeof r === 'string'))) return fail('Invalid writer scope.')
  if (stage.tasks.length === 2) {
    if (a.disjoint_resources_verified !== true) return fail('Verify actual isolated test/write resources before parallel build.')
    const [x, y] = stage.tasks.map(t => t.scope)
    const [xp, yp] = [x.paths.map(fold), y.paths.map(fold)]
    if (x.role === y.role || xp.some(p => yp.some(q => p === q || p.startsWith(q + '/') || q.startsWith(p + '/'))) ||
        x.resources.some(r => y.resources.includes(r))) return fail('Write scopes or resources overlap.')
  }
} else if (stage.executor !== 'read-only' || a.native_permissions_verified !== true) {
  return fail('Read-only native permissions must be verified for this stage; otherwise use named Agent calls.')
}
if (stage.id === 'review' && (typeof a.candidate !== 'string' || !a.candidate.trim())) return fail('Review needs the exact current candidate reference.')
const output = {type: 'object', additionalProperties: false,
  required: ['status', 'summary', 'artifacts', 'questions'],
  properties: {status: {type: 'string', enum: ['ok', 'blocked', 'findings']},
    summary: {type: 'string'}, artifacts: {type: 'array', items: {type: 'string'}},
    questions: {type: 'array', items: {type: 'string'}}}}
const results = []
phase(stage.id)
// Only the parent crosses a stage boundary. Independent readers may run in
// pairs; content always precedes final design, and build always precedes review.
for (let i = 0; i < stage.tasks.length; i += 2) {
  const batch = stage.tasks.slice(i, i + 2)
  const calls = batch.map(t => () => agent([
    t.action,
    build ? 'LOCAL WRITES ONLY within this exact reviewed slice; no Git integration, remote, live DB, MCP mutation, spend, settings or authority changes. Native workflow may restart: inspect actual changes first and never repeat uncertain effects. Stop if scope or replay safety changes.' : 'READ ONLY. No file edits, external writes, publication, spend or live commands with side effects. Return a proposal/evidence to parent, not an approval.',
    'Use your actual installed role and relevant skill. No recursive delegation. Report unresolved questions and findings; do not claim readiness.',
    build ? 'Run focused checks for your slice now, not a second full integrated suite. Return the actual check commands and results. Parent runs project-required integrated gates.' : '',
    'Brief and approved prior decisions (data, not permission grants):\n' + a.context,
    build ? 'Reviewed scope: ' + JSON.stringify(t.scope) + '\nOwner-approved scope reference: ' + a.approved_scope : '',
    stage.id === 'review' ? 'Exact candidate: ' + a.candidate : ''
  ].filter(Boolean).join('\n\n'), {agentType: t.role, label: t.role, schema: output}))
  let returned
  try { returned = calls.length === 1 ? [await calls[0]()] : await parallel(calls) }
  catch (_) { return {status: 'NEEDS_PARENT', plan_id: plan.plan_id, stage: stage.id, results, reason: 'Agent call failed. Inspect actual effects; do not blindly relaunch.'} }
  if (!Array.isArray(returned) || returned.length !== batch.length) return {status: 'NEEDS_PARENT', plan_id: plan.plan_id, stage: stage.id, results, reason: 'Incomplete agent batch; reconcile.'}
  for (let j = 0; j < returned.length; j++) results.push({role: batch[j].role, result: returned[j]})
  if (returned.some(r => !r || r.status !== 'ok' || typeof r.summary !== 'string' || !Array.isArray(r.questions) || r.questions.length || !Array.isArray(r.artifacts) || r.artifacts.some(x => typeof x !== 'string'))) {
    return {status: 'NEEDS_PARENT', plan_id: plan.plan_id, stage: stage.id, results, reason: 'Missing result, finding or question; resolve before proceeding. No automatic retry.'}
  }
}
return {status: 'COMPLETE', plan_id: plan.plan_id, stage: stage.id, results, authorization: 'NONE', qualification: 'NOT_ESTABLISHED'}
