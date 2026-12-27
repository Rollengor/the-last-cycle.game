# Roadmap

| Stage | Result | Gate to continue |
| --- | --- | --- |
| Phase 1: planning | These documents | Approved |
| **Phase 2: prototype** | Movement, combat, one wolf, loot, touch controls | Combat feels responsive in a playtest; art and audio sources chosen |
| **Phase 3: RPG systems** (built, awaiting playtest) | Levels, skills, inventory, equipment, crafting, quests, dialogue, saves | Systems work together and survive save/load |
| Phase 4a: Springlands | One finished region with final art, Willowbrook, 3 quests, the Ancient Root | Quality approved; frame rate measured on a phone |
| Phases 4b–5: content | Four more regions, bosses, full story, both endings | Playable start to finish in 2–3 hours |
| Phase 6: polish | Animation, effects, lighting, music | No placeholders left |
| Phase 7: testing | Balance, performance, full regression pass | No critical bugs |
| Phase 8: release | Signed Android build, iOS build, credits | Verified on real devices |

The Ancient Root is built in 4a so that the boss system is proven before four more bosses depend on it.

## Prototype playtest, 2026-12-27

- Combat responds immediately, and the warning before a lunge leaves enough time.
- The camera felt close; it was zoomed out to 0.8.
- The debug APK (before the zoom change) runs and plays well on an Android phone. Frame rate was not measured.
- The Wardens change to the story was approved.
- Still open from this gate: the source of final art and sound.

## Open decisions

| Decision | Needed by |
| --- | --- |
| Source of final art: 3D rendered to sprites, commissioned or licensed 2D, or generated images | Before Phase 4a |
| Source of music and sound | Before Phase 4a |
| Frame rate measured on a mid-range Android phone | Before Phase 4a |
| Mac or macOS runner, and an Apple Developer account | Before Phase 8 |
| Application ID and publisher name | Before Phase 8 |

## Main risks

- **Art volume.** 31 animated characters plus about 25 NPCs. Prove the pipeline on the hero, the wolf and one scene first.
- **Mobile performance is unverified** until it is measured on a phone.
- **Texture memory.** One region loaded at a time, one atlas set per region, capped frame counts.

## Noted for later

- **Full map:** add 3 to 4 more tree variants, so that woods don't repeat.
- **Final polish stage:** finish the graphics then. Until that stage, the current test map and models stay as they are.
