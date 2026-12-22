import fs from 'node:fs'
import { hash, instructions, notice, receipt } from './storage.mjs'

const load = name => fs.readFileSync(new URL(name, import.meta.url), 'utf8')
const { files, masters, loaders, version } = JSON.parse(load('./assets.json'))
const master = files['MASTER.md']
const block = files['AGENTS.addition.md']
const starter = files['AGENTS.md']
const license = files.LICENSE
const ignores = ['.master/', '.master-workflow-*/']
const eol = text => text.includes('\r\n') ? '\r\n' : '\n'
const lines = text => text.replaceAll('\r\n', '\n')
export { version }

if (JSON.parse(load('../package.json')).version !== version || hash(master) !== masters.at(-1) ||
    hash(block) !== loaders.at(-1) || starter !== '# Project agent instructions\n\n' + block ||
    license !== load('../LICENSE')) throw Error('Inconsistent installer. Obtain a verified package.')

function checkContext(text) {
  let fence
  let comment = false
  for (const line of text.split(/\r?\n/)) {
    if (fence) {
      if (line.trim().startsWith(fence) && [...line.trim()].every(c => c === fence[0])) fence = null
      continue
    }
    if (!comment) fence = /^\s*(`{3,}|~{3,})/.exec(line)?.[1]
    if (fence) continue
    for (const tag of line.match(/<!--|-->/g) ?? []) {
      if (comment === (tag === '<!--')) throw Error('Ambiguous Markdown comments. Review manually.')
      comment = !comment
    }
  }
  if (comment || fence || /<(?:pre|code|script|style|textarea|details|template)\b|<[a-z][^>]*\b(?:hidden|style|aria-hidden)\b/i.test(text))
    throw Error('Ambiguous Markdown context. Check fences, HTML and comments manually.')
}

function loader(text) {
  const markers = [...text.matchAll(/^<!-- (BEGIN|END) MASTER WORKFLOW -->(?=\r?$)/gm)]
  let prefix = text, suffix = '', current = false
  if (markers.length) {
    if (markers.length !== 2 || markers[0][1] !== 'BEGIN' || markers[1][1] !== 'END')
      throw Error('Malformed, reversed or duplicate markers. Reconcile manually.')
    const end = markers[1].index + markers[1][0].length
    const found = lines(text.slice(markers[0].index, end)) + '\n'
    if (!loaders.includes(hash(found))) throw Error('Modified managed block. Preserve edits outside the markers and compare to a trusted release.')
    prefix = text.slice(0, markers[0].index)
    suffix = text.slice(end)
    current = found === block
  }
  checkContext(prefix)
  const outside = (prefix + '\n' + suffix).normalize('NFKC').replace(/\p{Cf}/gu, '')
  if (/autonomous\s+mission\s+workflow|master[\s._-]*(?:workflow|md|orchestrat\w*|mission)|\.master\/|(?:begin|end)[\W_]*master|<!--[^>]*(?:begin|end|master)[^>]*workflow/i.test(outside))
    throw Error('Legacy workflow or ambiguous markers. Consolidate manually.')
  return { prefix, suffix, present: !!markers.length, current }
}

function exclusions(text) {
  const rules = lines(text).split('\n')
  const lastNegation = rules.findLastIndex(rule => rule.startsWith('!'))
  return ignores.filter(rule => !rules.slice(lastNegation + 1).some(line => line === rule || line === '/' + rule))
}

function recordText({ format, active, master, notice, loader, original }) {
  const data = { format, active, master, notice, loader }
  if (loader === 'append') data.original = original
  return JSON.stringify({ ...data, checksum: hash(JSON.stringify(data)) }, null, 2) + '\n'
}

function ownership(raw, active) {
  if (raw === null) return { format: 1, active, master: null, notice: null, loader: null }
  let data
  try { data = JSON.parse(raw) } catch { /* handled below */ }
  if (data?.format !== 1 || data.active !== active || recordText(data) !== raw ||
      !(data.master === null || masters.includes(data.master)) ||
      !(data.notice === null || data.notice === hash(license)) ||
      !(data.loader === null || data.loader === 'starter' ||
        (data.loader === 'append' && /^[a-f0-9]{64}$/.test(data.original))))
    throw Error('Invalid ownership record or changed override. Compare the private backup with both root instructions.')
  return data
}

export function analyze(before) {
  const active = before[instructions[1]]?.trim() ? instructions[1] : instructions[0]
  const rules = before[active]
  const installed = before['MASTER.md']
  const installedVersion = /^Version: (\d+(?:\.\d+){1,2})\b/m.exec(installed)?.[1]
  const info = { active, installed: installedVersion ?? (installed === null ? 'missing' : 'unknown'), issues: [] }
  const { issues } = info
  try {
    const managed = loader(rules ?? '')
    if (active === instructions[1] && before[instructions[0]] &&
        /master[\s._-]*(?:workflow|md|mission|orchestrat)|\.master\//i.test(before[instructions[0]]))
      throw Error('Override hides a possible workflow. Reconcile the two instruction files manually.')
    const owned = ownership(before[receipt], active)
    const missingRules = exclusions(before['.gitignore'] ?? '')
    const known = masters.includes(hash(lines(installed ?? '')))
    const modified = installed !== null && !known
    const outdated = known && lines(installed) !== master || managed.present && !managed.current
    if (!managed.present) issues.push('Missing active loader.')
    if (!installed) issues.push('Missing or empty MASTER.md.')
    if (modified) issues.push('Customized or newer MASTER.md. Compare manually. No downgrade.')
    if (outdated) issues.push('Recognized older kit. Use update.')
    if (!before[notice]) issues.push('Missing license notice.')
    if (missingRules.length) issues.push('Missing private exclusions: ' + missingRules.join(' '))
    if (before[notice] !== null && before[notice] !== license)
      throw Error('License collision. Preserve existing notices and reconcile manually.')
    const absent = !managed.present && installed === null && before[notice] === null && before[receipt] === null
    const state = modified ? 'modified' : outdated ? 'outdated' : absent ? 'missing' : issues.length ? 'partial' : 'current'
    return { ...info, state, managed, owned, missingRules }
  } catch (error) {
    issues.push(error.message)
    return { ...info, state: 'conflicted' }
  }
}

function append(text, addition) {
  const newline = eol(text)
  return text + (text && !text.endsWith('\n') ? newline : '') + addition.replaceAll('\n', newline)
}

function uninstall(before, { active, managed, owned }, changes) {
  if (!owned.loader && !owned.master && !owned.notice)
    throw Error('No verified CLI ownership. Keep existing files and review manual removal in QUICKSTART.')
  if (owned.loader && managed.present) {
    let { prefix, suffix } = managed
    if (owned.loader === 'starter' && lines(prefix) === starter.slice(0, -block.length)) prefix = ''
    suffix = suffix.replace(/^\r?\n/, '')
    if (!suffix && owned.loader === 'append' && hash(prefix.replace(/\r?\n$/, '')) === owned.original)
      prefix = prefix.replace(/\r?\n$/, '')
    const rest = prefix + suffix
    changes[active] = !rest && owned.loader === 'starter' ? null : rest
  } else if (managed.present) {
    throw Error('Preexisting loader. Keep its dependencies and review manual removal.')
  }
  if (owned.master && hash(before['MASTER.md']) === owned.master) changes['MASTER.md'] = null
  else if (before['MASTER.md'] != null) console.log('Keep unowned or changed MASTER.md and its notice.')
  if (owned.notice && hash(before[notice]) === owned.notice &&
      (changes['MASTER.md'] === null || before['MASTER.md'] === null)) changes[notice] = null
  else if (before[notice] !== null) console.log('Keep existing notice.')
  changes[receipt] = null
  console.log('Keep private exclusions, mission history and backups.')
}

export function plan(command, before, info) {
  const changes = {}
  const { state, active, owned, managed, missingRules } = info
  if (state === 'conflicted' || state === 'modified') throw Error('Resolve the reported conflict first.')
  if (command === 'remove') {
    if (missingRules.length) throw Error('Restore private ignore rules before removal.')
    uninstall(before, info, changes)
    return changes
  }
  if (state === 'current') return changes
  if (state === 'outdated' && command !== 'update') throw Error('Preview an explicit update first.')
  if (command === 'update' && !managed.present && !before['MASTER.md'])
    throw Error('No installation found. Use init.')
  if (missingRules.length) changes['.gitignore'] = append(before['.gitignore'] ?? '', missingRules.join('\n') + '\n')
  const old = before['MASTER.md']
  if (lines(old ?? '') !== master) {
    changes['MASTER.md'] = master.replaceAll('\n', eol(old ?? ''))
    owned.master = old === null || hash(old) === owned.master ? hash(changes['MASTER.md']) : null
  }
  if (before[notice] === null) {
    changes[notice] = license
    owned.notice = hash(license)
  }
  const rules = before[active]
  if (rules === null) {
    changes[active] = starter
    owned.loader = 'starter'
  } else if (!managed.present) {
    changes[active] = append(rules, block)
    owned.loader = 'append'
    owned.original = hash(rules)
  } else if (!managed.current) {
    changes[active] = managed.prefix + block.trimEnd().replaceAll('\n', eol(rules)) + managed.suffix
  }
  if (owned.master || owned.loader || owned.notice) {
    const record = recordText(owned)
    if (before[receipt] !== record) changes[receipt] = record
  }
  return changes
}
