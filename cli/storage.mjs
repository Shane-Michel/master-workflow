import fs from 'node:fs'
import path from 'node:path'
import { createHash, randomUUID } from 'node:crypto'

export const hash = data => data == null ? null : createHash('sha256').update(data).digest('hex')
export const pending = '.master-workflow-pending'
export const receipt = '.master-workflow-state/ownership.json'
export const notice = 'licenses/MASTER-Workflow-Kit.txt'
export const instructions = ['AGENTS.md', 'AGENTS.override.md']
const names = [...instructions, 'MASTER.md', notice, '.gitignore', receipt]
const stat = file => fs.lstatSync(file, { throwIfNoEntry: false })

// Check every component. lstat rejects junctions as well as symbolic links.
function directory(dir, optional = false) {
  const parent = path.dirname(dir)
  if (dir !== parent) directory(parent)
  const info = stat(dir)
  if (!info && optional) return false
  if (!info?.isDirectory()) throw Error('Expected a real directory. Review links and parent paths.')
  return true
}

function regular(file) {
  const info = stat(file)
  if (info && (!info.isFile() || info.nlink !== 1))
    throw Error('Unsafe file type or link. Use ordinary, unlinked files.')
  return info
}

function read(file) {
  if (!directory(path.dirname(file), true) || !regular(file)) return null
  const data = fs.readFileSync(file)
  const text = data.toString()
  if (text.includes('\0') || !Buffer.from(text).equals(data))
    throw Error('Expected UTF-8 text. Review binary files manually.')
  return text
}

// Git ignores do not protect files already in the index. Read names only,
// without invoking Git, its config, hooks or external filters.
function checkIndex(root) {
  let repo = root
  while (!stat(path.join(repo, '.git'))) {
    if (path.dirname(repo) === repo) return
    repo = path.dirname(repo)
  }
  let git = path.join(repo, '.git')
  if (!stat(git).isDirectory()) {
    const pointer = /^gitdir: ([^\r\n]+)\r?\n?$/.exec(read(git))
    if (!pointer) throw Error('Invalid Git directory pointer.')
    const location = path.resolve(repo, pointer[1])
    directory(location)
    const backlink = read(path.join(location, 'gitdir'))
    if (!backlink || path.resolve(location, backlink.trimEnd()) !== git)
      throw Error('Cannot verify Git worktree. Check its private files manually.')
    git = location
  }
  const file = path.join(git, 'index')
  if (!regular(file)) return
  const index = fs.readFileSync(file)
  const unsupported = () => { throw Error('Cannot verify this Git index. Check tracking manually and review supported index formats in QUICKSTART.') }
  if (index.toString('ascii', 0, 4) !== 'DIRC' || ![2, 3].includes(index.readUInt32BE(4))) unsupported()
  const prefix = path.relative(repo, root).split(path.sep).join('/').normalize().toLowerCase()
  let pos = 12
  for (let i = 0; i < index.readUInt32BE(8); i++) {
    const extra = index.readUInt16BE(pos + 60) & 0x4000
    const start = pos + (extra ? 64 : 62)
    const end = index.indexOf(0, start)
    if (end <= start) unsupported()
    const name = index.toString('utf8', start, end).normalize().toLowerCase()
    if (name.includes('\uFFFD')) unsupported()
    if (!prefix || name.startsWith(prefix + '/')) {
      const local = prefix ? name.slice(prefix.length + 1) : name
      if (/^\.master(?:\/|$|-workflow-)/.test(local))
        throw Error('Tracked private state under .master or .master-workflow-*. Ignore rules do not untrack files. ' +
          'Back up affected clones privately before reviewing tracking and history. Nothing will be untracked.')
    }
    pos += Math.ceil((end + 1 - pos) / 8) * 8
  }
  while (pos < index.length - 20) {
    if (!/^[A-Z]/.test(index.toString('ascii', pos, pos + 4))) unsupported()
    pos += 8 + index.readUInt32BE(pos + 4)
  }
  if (pos !== index.length - 20 ||
      !createHash('sha1').update(index.subarray(0, pos)).digest().equals(index.subarray(pos))) unsupported()
}

function snapshot(root) {
  directory(root)
  directory(path.join(root, '.master'), true)
  checkIndex(root)
  return Object.fromEntries(names.map(name => {
    try {
      return [name, read(path.join(root, name))]
    } catch (error) {
      throw Error(name + ' — ' + error.message)
    }
  }))
}

export function inspect(root) {
  if (root === path.parse(root).root || root.split(path.sep).some(
    part => /^(?:\.git|\.master|\.master-workflow-.*)$/i.test(part)))
    throw Error('Select a project outside private directories and filesystem roots.')
  directory(root)
  if (stat(path.join(root, pending)))
    throw Error('Pending operation. Stop writers and inspect the pending journal and backups per QUICKSTART before retrying.')
  return snapshot(root)
}

export function nested(root) {
  const dirs = [root]
  let count = 0
  while (dirs.length) {
    const dir = dirs.pop()
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      if (dir !== root && instructions.includes(entry.name)) count++
      if (entry.isDirectory() && !/^(?:\.git|node_modules|\.master|\.master-workflow-.*)$/.test(entry.name))
        dirs.push(path.join(dir, entry.name))
    }
  }
  return count
}

export function apply(root, before, changes) {
  const work = path.join(root, pending)
  const expected = { ...before }
  const entries = Object.entries(changes)
  const journal = { format: 'master-workflow-cli-1', files: {} }
  const finished = []
  let lock
  function check() {
    const now = snapshot(root)
    if (lock && stat(work)?.ino !== lock.ino) throw Error('Pending directory changed.')
    if (names.some(name => now[name] !== expected[name])) throw Error('Project changed. Review before retrying.')
  }
  function archive(label) {
    const backup = '.master-workflow-' + label + '-' + randomUUID()
    fs.renameSync(work, path.join(root, backup))
    console.log('Private backup', backup)
  }
  function replace(name, value) {
    const dest = path.join(root, name)
    const parent = path.dirname(dest)
    if (!directory(parent, true)) fs.mkdirSync(parent, { mode: name === receipt ? 0o700 : 0o755 })
    const temp = path.join(work, randomUUID())
    const mode = journal.files[name].mode
    if (value !== null) {
      fs.writeFileSync(temp, value, { flag: 'wx', mode: 0o600 })
      fs.chmodSync(temp, mode)
    }
    check()
    if (value === null) fs.renameSync(dest, temp)
    else fs.renameSync(temp, dest)
    expected[name] = value
  }

  check()
  // Verify existing parents and replacement permissions before taking the lock.
  for (const [name] of entries) {
    const parent = path.dirname(path.join(root, name))
    const existing = directory(parent, true) ? parent : root
    fs.accessSync(existing, fs.constants.W_OK | fs.constants.X_OK)
    if (stat(existing).dev !== stat(root).dev)
      throw Error('A destination is on another filesystem. Use manual setup.')
  }
  fs.mkdirSync(work, { mode: 0o700 }) // exclusive, also blocks the Python updater
  lock = stat(work)
  try {
    check()
    // Protect the entire journal before saving any originals. This travels
    // with the backup even if rollback restores an older project .gitignore.
    fs.writeFileSync(path.join(work, '.gitignore'), '*\n', { flag: 'wx', mode: 0o600 })
    for (const [name, value] of entries) {
      const original = before[name]
      const copy = randomUUID()
      const mode = original == null ? (name === receipt ? 0o600 : 0o644)
        : regular(path.join(root, name)).mode & 0o777
      if (original !== null) fs.writeFileSync(path.join(work, copy), original, { flag: 'wx', mode: 0o600 })
      journal.files[name] = { before: hash(original), after: hash(value), copy, mode }
    }
    fs.writeFileSync(path.join(work, 'journal.json'), JSON.stringify(journal, null, 2), { flag: 'wx', mode: 0o600 })
    for (const [name, value] of entries) {
      check()
      replace(name, value)
      finished.push(name)
    }
    check()
    archive('backup')
  } catch (error) {
    try {
      for (const name of finished.reverse()) replace(name, before[name])
      check()
      archive('rolled-back')
    } catch {
      throw Error('Changes interrupted. Keep the pending directory and follow QUICKSTART recovery. Preserve newer edits.')
    }
    throw error
  }
}
