import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { Job, View } from '../types'

const PANE = 'render-progress'
const PERIOD = 2000
// A job that has not moved for this long, and is not finished, has stopped.
const STALE = 600
const NAMES: Record<string, string> = {
  hero: 'Герой',
  wolf: 'Вовк',
  npc: 'Жителі',
  ground: 'Земля карти',
  props: "Об'єкти карти",
}

const view = atom(
  { plugin: 'render-progress', key: 'view' } as const,
  { jobs: [], now: 0 } as View,
  { shape: 'view-1' },
)

const clock = (seconds: number) => {
  const whole = Math.max(0, Math.round(seconds))

  return `${Math.floor(whole / 60)}:${String(whole % 60).padStart(2, '0')}`
}

const percent = (job: Job) => Math.floor((100 * job.done) / Math.max(1, job.total))

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    // The session may start in a folder below the project.
    let root = e.cwd
    while (root.length > 1 && !(await $.fs.exists(`${root}/project.godot`))) {
      root = root.slice(0, root.lastIndexOf('/')) || '/'
    }
    if (!(await $.fs.exists(`${root}/project.godot`))) return next(e)
    const folder = `${root}/build/progress`

    const poll = async () => {
      const jobs: Job[] = []
      if (await $.fs.exists(folder)) {
        for (const entry of await $.fs.list(folder)) {
          if (!entry.name.endsWith('.json')) continue
          try {
            jobs.push(JSON.parse(await $.fs.read(`${folder}/${entry.name}`)))
          } catch {
            // Replaced while being read; the next round has it.
          }
        }
      }
      jobs.sort((a, b) => b.started - a.started)
      const now = (await $.clock.now()) / 1000
      const running = jobs.filter(j => j.done < j.total && now - j.updated < STALE)
      const total = running.reduce((sum, j) => sum + j.total, 0)
      const done = running.reduce((sum, j) => sum + j.done, 0)
      $.ui.status(total ? `Рендер: ${Math.floor((100 * done) / total)}%` : undefined)
      // Only a running job makes the time move; otherwise nothing is redrawn.
      const before = await read($, view)
      if (running.length || JSON.stringify(before.jobs) !== JSON.stringify(jobs)) {
        await update($, view, () => ({ jobs, now }))
      }
    }

    await $.command.register({
      name: 'render-progress',
      description: 'Show the progress of art renders in a pane',
    })
    void $.ui.open({ id: PANE, title: 'Рендер' })
    await poll()
    $.clock.every(PERIOD, () => void poll())

    return next(e)
  })

  on('command.run', { command: 'render-progress' }, async $ => {
    await $.ui.open({ id: PANE, title: 'Рендер' })

    return { text: 'Панель рендерингу відкрита.' }
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text } = $.ui.resolve(e)
    const { jobs, now } = await read($, view)
    const width = Math.max(10, Math.min(30, e.props.bodyColumns - 8))

    return (
      <Box flexDirection="column" gap={1}>
        {jobs.length === 0 && <Text dimColor>Рендерів ще не було.</Text>}
        {jobs.map(job => {
          const isDone = job.done >= job.total
          const isStopped = !isDone && now - job.updated >= STALE
          const spent = (isDone || isStopped ? job.updated : now) - job.started
          const filled = Math.round((width * job.done) / Math.max(1, job.total))
          const left = job.done ? (spent / job.done) * (job.total - job.done) : 0

          return (
            <Box flexDirection="column">
              <Text bold>{NAMES[job.job] ?? job.job}</Text>
              <Text>
                {'█'.repeat(filled) + '░'.repeat(width - filled)} {percent(job)}%
              </Text>
              <Text dimColor>
                {job.done} з {job.total}, минуло {clock(spent)}
                {isDone ? ', готово' : isStopped ? ', зупинено' : job.done ? `, лишилось ~${clock(left)}` : ''}
              </Text>
            </Box>
          )
        })}
      </Box>
    )
  })
}
