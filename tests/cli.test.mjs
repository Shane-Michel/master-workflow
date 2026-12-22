import assert from 'node:assert/strict'
import { execFileSync, spawnSync } from 'node:child_process'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import test from 'node:test'
import { analyze, plan } from '../cli/project.mjs'
import { apply, inspect, notice, pending, receipt } from '../cli/storage.mjs'

const cli = path.resolve('cli/main.mjs')
const read = file => fs.readFileSync(file, 'utf8')
const block = read('templates/AGENTS.addition.md')
const master = read('templates/MASTER.md')
const version = JSON.parse(read('release.json')).version
const starter = '# Project agent instructions\n\n' + block
const a = 'AGENTS.md', o = 'AGENTS.override.md', m = 'MASTER.md'
const crlf = text => text.replaceAll('\n', '\r\n')

function fixture(t, initial = {}) {
  const dir = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'kit café ')))
  assert.ok(!dir.startsWith(process.cwd() + path.sep))
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }))
  const file = name => path.join(dir, name)
  function put(name, data) {
    fs.mkdirSync(path.dirname(file(name)), { recursive: true })
    fs.writeFileSync(file(name), data)
  }
  for (const [key, value] of Object.entries(initial)) put(key, value)
  const snapshot = () => fs.readdirSync(dir, { recursive: true }).sort().map(name => {
    const info = fs.lstatSync(file(name), { bigint: true })
    return [name, info.mtimeNs, info.isFile() ? fs.readFileSync(file(name)) : null]
  })
  function run(command, args = [], exit = 0) {
    const before = snapshot()
    const result = spawnSync(process.execPath, [cli, command, ...args], { cwd: dir, encoding: 'utf8' })
    const out = result.stdout + result.stderr
    assert.equal(result.status, exit, out)
    if (exit || !['init', 'remove', 'update'].includes(command) || args.includes('--dry-run'))
      assert.deepEqual(snapshot(), before)
    return out
  }
  return { dir, file, put, get: key => read(file(key)), snapshot, run }
}

test('usage, version, explicit path, noninteractive approval, previews and missing state', t => {
  const { dir, run } = fixture(t)
  assert.match(run('--help'), /doctor/)
  assert.equal(run('--version').trim(), version)
  assert.match(run('status'), /missing/)
  assert.match(run('doctor', [], 1), /Missing/)
  run('status', ['--yes'], 2)
  run('init', ['--force'], 2)
  run('init', ['.', '..'], 2)
  run('update', ['--yes'], 1)
  assert.match(run('init', [], 2), /--yes/)
  assert.ok(run('init', [dir, '--dry-run', '--yes']).includes(JSON.stringify(dir)))
})

test('starter lifecycle, repeated init/update, doctor, removal with private history', t => {
  const { run, file, get, snapshot, put, dir } = fixture(t)
  run('init', ['--yes'])
  assert.equal(get(a), starter)
  assert.equal(get(m), master)
  assert.equal(get(notice), read('LICENSE'))
  assert.equal(get('.gitignore'), '.master/\n.master-workflow-*/\n')
  const original = snapshot()
  for (const cmd of ['init', 'update']) assert.match(run(cmd, ['--yes']), /Already current/)
  assert.deepEqual(snapshot(), original)
  assert.match(run('status'), /current/)
  put('sub/' + o, 'scope')
  put('.master/history', 'private')
  assert.match(run('doctor'), /Nested instruction files: 1/)
  run('remove', ['--dry-run'])
  run('remove', ['--yes'])
  for (const name of [a, m, receipt, notice]) assert.ok(!fs.existsSync(file(name)))
  assert.equal(get('.master/history'), 'private')
  assert.equal(get('sub/' + o), 'scope')
  assert.equal(fs.readdirSync(dir).filter(name => name.startsWith('.master-workflow-backup-')).length, 2)
})

for (const { name, text, refuse } of JSON.parse(read('tests/parity.json'))) {
  test('Python parity / ' + name, t => {
    const original = text.replaceAll('{{loader}}', block)
    const { run, get } = fixture(t, { [a]: original })
    run('init', ['--yes'], refuse ? 1 : 0)
    if (!refuse) {
      assert.equal(get(a), original.includes(block) ? original :
        original + (original.endsWith('\n') ? '' : '\n') + (original.includes('\r\n') ? crlf(block) : block))
    }
  })
}

test('override and CRLF preserve inactive rules, unrelated notices, ignore entries and later additions', t => {
  const original = { [a]: 'inactive', [o]: 'Café\r\nNo final newline', LICENSE: 'terms',
    'package.json': '{}', 'package-lock.json': '{}', '.gitignore': 'temp\r\n.master/\r\n', [notice]: read('LICENSE') }
  const { get, put, run } = fixture(t, original)
  assert.match(run('init', ['--yes']), /AGENTS.override/)
  assert.equal(get(o), original[o] + '\r\n' + crlf(block))
  put(o, get(o) + 'New rule\r\n')
  run('remove', ['--yes'])
  assert.equal(get(o), original[o] + '\r\nNew rule\r\n')
  assert.equal(get('.gitignore'), original['.gitignore'] + '.master-workflow-*/\r\n')
  for (const key of [a, notice, 'package.json', 'package-lock.json', 'LICENSE']) assert.equal(get(key), original[key])
})

test('starter with later additions retains just project rules', t => {
  const { run, put, get } = fixture(t)
  run('init', ['--yes'])
  put(a, get(a) + 'local\n')
  run('remove', ['--yes'])
  assert.equal(get(a), 'local\n')
})

test('whitespace override, recognized upgrade, preview, backup and manual ownership', t => {
  const old = master.replace('Version: ' + version, 'Version: 1.3.0')
    .replace('Updated: 2026-12-22', 'Updated: 2026-12-18')
    .replace('"instructions_version": "' + version, '"instructions_version": "1.3.0')
  const original = 'local\n' + block
  const { run, get, dir } = fixture(t, { [m]: old, [a]: original, [o]: ' \n' })
  assert.match(run('status'), /1.3.0.*outdated/)
  run('init', ['--yes'], 1)
  run('update', ['--dry-run'])
  run('update', ['--yes'])
  const backup = fs.readdirSync(dir).find(name => name.startsWith('.master-workflow-backup-'))
  assert.equal(get(backup + '/' + JSON.parse(get(backup + '/journal.json')).files[m].copy), old)
  assert.equal(get(m), master)
  assert.equal(get(a), original)
  assert.equal(get(o), ' \n')
  run('remove', ['--yes'], 1)
  const windows = fixture(t, { [m]: crlf(old), [a]: crlf(original) })
  windows.run('update', ['--yes'])
  assert.equal(windows.get(m), crlf(master))
  assert.equal(windows.get(a), crlf(original))
  windows.run('doctor')
})

test('refuse customized files, hidden markers, invalid text and unsafe file types without disclosure', t => {
  for (const files of [{ [m]: 'Version: 99.1.0\nPRIVATE' }, { [a]: block.replace('read', 'PRIVATE') },
    { [a]: '<pre>\n' + block + '</pre>' }, { [a]: 'BEGIN MAST\u200BER WORKFLOW' },
    { [notice]: 'PRIVATE' }, { [a]: Buffer.from([255]) }, { [o]: 'priority', [a]: block },
    { [receipt]: '{PRIVATE' }, { 'licenses': 'PRIVATE' }, { '.master': 'PRIVATE' }]) {
    const { run } = fixture(t, files)
    for (const cmd of ['init', 'update', 'remove', 'doctor'])
      assert.doesNotMatch(run(cmd, cmd === 'doctor' ? [] : ['--yes'], 1), /PRIVATE/)
  }
})

test('symlinks, linked parents, hard links and directories are refused', t => {
  const { run, file, dir, put } = fixture(t, { external: 'safe' })
  fs.mkdirSync(file('sub'))
  fs.symlinkSync(file('sub'), file('link'), 'junction')
  run('init', [file('link'), '--yes'], 1)
  put('sub/child/keep', '')
  run('init', [file('link/child'), '--yes'], 1)
  fs.symlinkSync(file('sub'), file('licenses'), 'junction')
  run('init', [dir, '--yes'], 1)
  fs.unlinkSync(file('licenses'))
  fs.linkSync(file('external'), file(a))
  run('init', ['--yes'], 1)
  fs.unlinkSync(file(a))
  fs.mkdirSync(file(a))
  run('init', ['--yes'], 1)
})

test('lost metadata, customizations, new override or missing exclusions cannot force deletion', t => {
  for (const name of [receipt, m, a, o, '.gitignore']) {
    const { run, put, file, get } = fixture(t)
    run('init', ['--yes'])
    if (name === receipt) fs.unlinkSync(file(name))
    else put(name, name === a ? get(name).replace('read', 'custom') : 'custom')
    run('remove', ['--yes'], 1)
    if (name === receipt) assert.match(run('doctor'), /No CLI record/)
    else run('doctor', [], 1)
  }
})

test('existing identical MASTER and notice are never adopted', t => {
  const { run, get } = fixture(t, { [m]: master, [notice]: read('LICENSE'), [a]: '' })
  run('init', ['--yes'])
  run('remove', ['--yes'])
  assert.equal(get(m), master)
  assert.equal(get(a), '')
  assert.equal(get(notice), read('LICENSE'))
})

test('Git index blocks tracked state in repository or worktree, target stays local', t => {
  const { run, dir, file, put } = fixture(t, { '.master/history': 'private' })
  const git = (...args) => execFileSync('git', args, { cwd: dir })
  git('init', '--quiet')
  git('add', '-f', '.master/history')
  assert.match(run('init', ['--yes'], 1), /Tracked private/)
  put('child/app', 'ok')
  run('init', [file('child'), '--yes'])
  assert.ok(!fs.existsSync(file(a)))
  const linked = fixture(t)
  const location = file('.git/worktrees/sample')
  put('.git/worktrees/sample/gitdir', linked.file('.git') + '\n')
  linked.put('.git', 'gitdir: ' + location + '\n')
  linked.put('.master/secret', 'private')
  fs.copyFileSync(file('.git/index'), path.join(location, 'index'))
  linked.run('init', ['--yes'], 1)
  fs.unlinkSync(path.join(location, 'index'))
  linked.run('init', ['--yes'])
  linked.run('doctor')
})

test('concurrent writer, stale plan and pending operations block changes', t => {
  const { run, dir, put, snapshot } = fixture(t)
  const before = inspect(dir)
  const changes = plan('init', before, analyze(before))
  put(o, 'new instructions')
  const current = snapshot()
  assert.throws(() => apply(dir, before, changes), /changed/)
  assert.deepEqual(snapshot(), current)
  put(pending + '/journal.json', '{}')
  assert.match(run('doctor', [], 1), /Pending/)
  run('init', ['--yes'], 1)
})

for (const edit of [false, true]) {
  test('injected partial failure ' + (edit ? 'preserves intervening work' : 'restores originals'), t => {
    const { dir, put, file, get, run } = fixture(t, { '.gitignore': 'keep', [a]: 'local' })
    const before = inspect(dir)
    const changes = plan('init', before, analyze(before))
    const rename = fs.renameSync
    fs.renameSync = (from, to) => {
      if (to === file(a)) {
        if (edit) put(m, 'intervening work')
        throw Error('injected')
      }
      rename(from, to)
    }
    try {
      assert.throws(() => apply(dir, before, changes), edit ? /interrupted/ : /injected/)
    } finally { fs.renameSync = rename }
    assert.equal(get(a), 'local')
    if (edit) {
      assert.equal(get(m), 'intervening work')
      assert.ok(fs.existsSync(file(pending + '/journal.json')))
      run('doctor', [], 1)
    } else {
      assert.equal(get('.gitignore'), 'keep')
      assert.ok(!fs.existsSync(file(m)))
      assert.ok(!fs.existsSync(file(pending)))
      run('init', ['--yes'])
    }
  })
}

test('backup stays ignored before first write and after rolling back ignore rules', t => {
  const { dir, file, run } = fixture(t, { [a]: 'local' })
  const git = (...args) => execFileSync('git', args, { cwd: dir, encoding: 'utf8' })
  git('init', '--quiet')
  const status = () => git('status', '--porcelain', '--untracked-files=all')
  const original = status()
  const before = inspect(dir)
  const changes = plan('init', before, analyze(before))
  const rename = fs.renameSync
  let pendingStatus
  fs.renameSync = (from, to) => {
    if (to === file('.gitignore')) pendingStatus = status()
    if (to === file(a)) throw Error('injected')
    rename(from, to)
  }
  try {
    assert.throws(() => apply(dir, before, changes), /injected/)
  } finally { fs.renameSync = rename }
  assert.equal(pendingStatus, original)
  assert.equal(status(), original)
  run('init', ['--yes'])
  assert.doesNotMatch(status(), /\.master/)
})

test('remove restores original trailing bytes without later additions', t => {
  for (const text of ['rules', 'rules\r\nline', 'rules\n', 'rules\r\n']) {
    const { run, get } = fixture(t, { [a]: text })
    run('init', ['--yes'])
    run('remove', ['--yes'])
    assert.equal(get(a), text)
  }
})

test('malformed and hidden markers or unknown ownership fields require review', t => {
  for (const rules of ['<div hidden>\n' + block + '</div>', '<template>\n' + block + '</template>',
    '<div style="display:none">\n' + block + '</div>', '<!-- BEGIN MASTR WORKFLOW -->']) {
    const { run } = fixture(t, { [a]: rules })
    run('init', ['--yes'], 1)
  }
  const { run, get, put } = fixture(t)
  run('init', ['--yes'])
  const data = JSON.parse(get(receipt))
  put(receipt, JSON.stringify({ ...data, local: 'keep' }, null, 2) + '\n')
  run('remove', ['--yes'], 1)
  put(receipt, JSON.stringify({ ...data, master: null }, null, 2) + '\n')
  run('remove', ['--yes'], 1)
})

test('interactive branch asks once, respects no and applies yes', t => {
  const { dir, snapshot, get } = fixture(t)
  const before = snapshot()
  for (const answer of ['no', 'yes']) {
    const result = spawnSync(process.execPath, ['--input-type=module', '-e', `
      import { pathToFileURL } from 'node:url'
      process.stdin.isTTY = process.stdout.isTTY = true
      await import(pathToFileURL(process.argv[1]))
    `, cli, 'init'], { input: answer + '\n', cwd: dir, encoding: 'utf8' })
    assert.equal(result.status, answer === 'no' ? 2 : 0, result.stderr)
    assert.equal(result.stdout.split('Apply these changes?').length, 2)
    if (answer === 'no') assert.deepEqual(snapshot(), before)
    else assert.equal(get(a), starter)
  }
})
