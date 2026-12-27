import { expect, test } from 'claude-code/testing'

test('the pane shows percent and time for a job', async ($, on) => {
  const job = { job: 'ground', done: 3, total: 15, started: 0, updated: 60 }
  on('state.get', () => ({ value: { value: { shape: 'view-1', value: { jobs: [job], now: 60 } }, version: 1 } }))

  const ui = await $.ui.mount({
    plugin: 'render-progress',
    component: 'Pane',
    requestId: 'render-progress',
    surface: 'terminal',
    props: {
      title: 'Рендер',
      isFocused: false,
      bodyColumns: 40,
      placement: 'dock',
      scroll: { offset: 0, bodyRows: 20 },
      view: {},
    },
  })

  expect((await ui.find({ type: 'Text', text: /%/ }))?.text).toMatch(/20%/)
  await ui.unmount()
})
