export type Job = {
  job: string
  done: number
  total: number
  started: number
  updated: number
}

export type View = { jobs: Job[]; now: number }

declare module 'claude-code' {
  interface PluginState {
    'render-progress': { view: Shaped<View> }
  }
}
