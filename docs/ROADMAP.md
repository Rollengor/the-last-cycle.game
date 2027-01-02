# Roadmap

| Stage | Result | Gate to continue |
| --- | --- | --- |
| Phase 1: planning | These documents | Approved |
| **Phase 2: prototype** | Movement, combat, one wolf, loot, touch controls | Combat feels responsive in a playtest; art and audio sources chosen |
| **Phase 3: RPG systems** (passed: playtested on a phone, version 0.6.0) | Levels, skills, inventory, equipment, crafting, quests, dialogue, saves | Systems work together and survive save/load |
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

## Art baseline, 2026-12-27

The basic graphics and models are settled: models built in code and rendered to sprites with Blender, in the muted valley style. This test map and the zoom of 0.55 have been checked on a PC only.

## Art restart, 2026-12-29

The isometric view and the Blender renders are replaced by a top-down view in pixel art. Phase 4a continues on it: final places, characters and monsters, drawn one at a time, then the Ancient Root.

## Phase 4a, 2026-12-30

Springlands is complete to the talk with Edward after the Root: three places on painted maps, the boss, the healed region with Nature's Grasp, and CC0 music and sound chosen by the player. The player has played it up to and including step 5 (the maps and the boss) on a PC. The tests walk the main road from a new game to the end.

Gate, 2026-12-30: the player tried the debug APK on a Samsung Galaxy A36 (SM-A366B) and reports a steady 110–120 frames a second, everything working and a comfortable boss fight.

Still drawn by stand-ins: the Ancient Root and its nodes, the townspeople, and the things in the world (see `PLACEHOLDERS.md`). The player closed Phase 4a with them: final models come at the very end, in Phase 6.

Balance, from the data and a scripted fight: a regular enemy falls to 3–5 basic hits, the hero survives 6–8 regular hits, and the Root (2600 health) lasts a careful script 70–90 s, so a person should need the targeted 2–4 minutes or a little less.

## Phase 4b: Crimsonlands, started 2026-12-30

The player approved the plan and painted three maps: the village of Crimson Ford, its fields and orchards, and the Scarecrow King's field. The road from Willowbrook leaves by the east once the Root is beaten; the village's two western roads lead to the fields and to the King.

Steps: (1) maps and roads, then the player walks them; (2) enemies on stand-ins; (3) townspeople, quests, dialogue and finds, then a playthrough up to the boss; (4) the Scarecrow King, the Seal of Memory, Echo Sight, healing; (5) music, chosen by the player; (6) balance, tests, documents and a final playthrough. Steps 1 to 3 are built. On 2026-12-31 the player reported that they played them and everything works well.

Step 4 is built, and the player tried it on 2026-12-31 and reports that everything works: the Scarecrow King on a stand-in, the quest "The King's Song" (Marta, then the King, then Edward), Echo Sight with the hidden room at the ruined farm, and the healed region. His numbers are draft. Step 5 is done: the player chose the music of the Ford, the fields and the King. To try it: `godot --path . -s tools/play_region2.gd`.

Balance, 2026-12-31, from the data and a scripted fight: the experience of Crimsonlands was lowered, so that the main road ends at about level 7 and a full clear at level 7-8. A careful script beats the Root (level 4) and the King (level 6) in a little over two minutes each; the King's damage was lowered by about a sixth, and he still costs more potions than the Root. The player then played the region through and reports that everything works. Phase 4b is closed with stand-ins for its enemies, people and boss. Its frame rate has not been measured on a phone.

## Phase 5: the Silverlands, started 2026-12-31

The player approved the plan and painted three maps: the town of Frosthaven, the frozen lake with its ruins, and the Ice King's ring. A road north out of the Crimson fields opens once the Scarecrow King is at rest; from Frosthaven the west road leads to the lake and the north road to the ring.

Planned: five enemies (frost wolf, snow spirit that shoots, frozen knight with a shield, icicle trap, a rare bear), about five townspeople, the Ice King in three phases, the Seal of Stillness and Frost Step. The town shows that the Guardians stopped time on purpose, Edward among them.

Steps: (1) maps and roads, then the player walks them; (2) enemies on stand-ins; (3) townspeople, quests, dialogue and finds; (4) the Ice King, Frost Step, healing; (5) music; (6) balance and a final playthrough. Steps 1 to 4 are built. The player tried steps 2 and 3 and found them good. The Ice King freezes the floor (it slows), raises walls about the hero and, in his last third, holds his shards in the air before letting them go. His seal gives Frost Step, which crosses the water round the islet and the crevasse north of the lake, and the region thaws. Step 5 is built: the player chose CC0 tracks for the town, the lake and the ring, and the Ice King. Step 6 is built, 2026-12-31: with everything done the hero ends the region at level 10; the common enemies hit harder, the frozen knight and the Ice King were tuned, and the tests play the region from the fields to the thaw. The player played it through on 2026-12-31 and found it good: Phase 5 is closed. The frame rate on a phone is not measured. The player walked the maps of step 1 on 2026-12-31 and found them good. The knight's shield stops three quarters of a blow from ahead while he is not striking.

## Phase 5b: Emeraldlands, started 2027-01-02

The player approved the plan and painted three maps: the town of Sunhaven, the sunken gardens with the old observatory, and the Sun Court. The maps show a scorched land: this is what has become of the green country under a sun that does not set, and it greens again once the Colossus is at rest. The road to Sunhaven leaves Frosthaven by the east once the winter is over.

Planned: five enemies (a sand panther that strikes twice, a sunflower that shoots a ray, a bronze scarab with a shell ahead, a light bearer that shields the others, a rare golden lion), about five townspeople, the Solar Colossus in three phases (its noon blast is hidden from behind a pillar), the Seal of Strength and Sunburst, which lights dead sun crystals that open stone ways. The observatory shows that the seals are parts of one mechanism, and who wrote the Warden's pages.

Steps: (1) maps and roads, then the player walks them; (2) enemies on stand-ins; (3) townspeople, quests, dialogue and finds; (4) the Colossus, Sunburst, healing; (5) music; (6) balance and a final playthrough. Step 1 is built: the canals are crossed at three bridges, and the strip between the two eastern arms of the gardens is left closed, for Sunburst. The player walked the maps. Step 2 is built: the five enemies live in the gardens, on stand-ins; the light of a bearer stops seven tenths of a blow on those within 4.5 m. Step 3 is built: Samira, Idris, Nura, Yusuf and Zaid in Sunhaven, seven quests, the pages of Oren and his grave, and the Long Day set; the main road ends with Edward reading the drawing of the engine. Step 4 is built: the Colossus sends rings of stone with a way through them, turns a ray that pillars stop, and burns the court at noon, which only a pillar shelters from; three pillars fall in the last phase. Sunburst raises the sunken bridge to the strip between the canals and opens the vault in the observatory, and rain falls on the healed region. Step 5: the player chose CC0 tracks for Sunhaven and for the gardens and court; the Colossus still fights to the first boss track, and the player chose to keep it. Step 6 is built, 2027-01-02: with everything done the hero ends the region at level 13; the Colossus was lowered to 4600 health, so that a scripted fight takes under two minutes without blocking and under four with the shield up, and the tests play the region from Frosthaven to the rain. To try the region: `godot --path . -s tools/play_region4.gd`; the boss: `godot --path . -s tools/play_colossus.gd`.

After the phone test of 2027-01-02: a second bridge opens the north-east of the gardens, the Sun Court waits for its quest, saving and leaving are separate buttons, and a waystone in each of the four towns takes the hero to any other whose road is open.

## Phase 5c: Ashlands, started 2027-01-02

The player approved the plan and painted three maps: the Last Refuge, the Ash Wastes with their rivers of fire, and the seat of Aurex under the Tree of Time. The road south leaves Sunhaven once the Colossus rests.

Planned: five enemies (an ash hound, an ember spirit, a burnt-out husk that bursts when it dies, an obsidian guard with a shield, one rare beast), Cyrus and three or four others with about five quests, Aurex in three phases as a trial rather than an enemy, then the choice between the two endings.

Steps: (1) maps and roads; (2) enemies on stand-ins; (3) townspeople, quests, dialogue and finds; (4) Aurex and the endings; (5) music; (6) balance and a final playthrough. Step 1 is built: the town and the wastes are toned from snow-white to ash, which also drifts from the sky; the island in the ring of fire is reached by Frost Step. Step 2 is built: ash hounds, ember spirits, burnt husks, obsidian guards and the cinder drake live in the wastes, on stand-ins. Step 3 is built: Cyrus, Hesta, Vesper and Taya in the refuge, seven quests, the four Guardians named (the fourth is Ilva), finds and the Embers set; the main road so far takes a question to Edward and three splinters of the Tree to Cyrus. Step 4 is built: Aurex fights as the four Wardens did, a phase for each pair, the seals of the floor lighting as he goes; then the Tree waits for the choice, which is asked twice and told in five parts. The dawn stops the ash and brings rain to the three places; eternity leaves them. Step 5 is built: the player chose CC0 tracks for the refuge, for the wastes and the hall, for Aurex and for the epilogue. Step 6 is built: with everything done the hero ends the game at level 16, the last; Aurex was raised to 7000 health, so that a scripted fight takes a little over three minutes with the shield up and under two without blocking; the tests play the region from Sunhaven to the new dawn. To try the trial: `godot --path . -s tools/play_aurex.gd`. To try it: `godot --path . -s tools/play_region5.gd`.

## Open decisions

| Decision | Needed by |
| --- | --- |
| Mac or macOS runner, and an Apple Developer account | Before Phase 8 |
| Application ID and publisher name | Before Phase 8 |

## Main risks

- **Art volume.** 31 animated characters plus about 25 NPCs. Prove the pipeline on the hero, the wolf and one scene first.
- **Mobile performance** is measured for Springlands on one phone only; later regions need their own check.
- **Texture memory.** One region loaded at a time, one atlas set per region, capped frame counts.

## Noted for later

- **Full map:** add 3 to 4 more tree variants, so that woods don't repeat.
- **Final polish stage:** finish the graphics then. Until that stage, the current test map and models stay as they are.
