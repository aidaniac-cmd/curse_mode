import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { RINGS, ACCESSORIES } from "./rings.js";
import { BOONS } from "./boons.js";
import { GUIDE_RECIPES } from "./guide_recipes.generated.js";

const BOOKS = Object.freeze({
  "cursefall:accessory_guide": "accessories",
  "cursefall:boss_guide": "bosses",
  "cursefall:curse_boon_guide": "curses",
  "cursefall:progression_guide": "progression",
});

const ACQUISITION = Object.freeze({
  "cursefall:iron_heart": "20% drop from Iron Golems.",
  "cursefall:piglin_gloves": "20% accessory roll in Bastion chests.",
  "cursefall:hermes_boots": "20% accessory roll in Mineshaft chests.",
  "cursefall:antidote": "10% drop from Bees.",
  "cursefall:quiver": "5% drop from Skeletons and Strays.",
  "cursefall:sturdy_string": "5% drop from Spiders and Cave Spiders.",
  "cursefall:melee_emblem": "Sneak-use 20 emeralds on a blacksmith villager.",
  "cursefall:wither_emblem": "Inside every Wither Goodie Bag.",
  "cursefall:ender_dragon_emblem": "Inside every Dragon Goodie Bag.",
  "cursefall:rubber_duck": "25% special-item roll in Boonmaster Dungeon chests.",
  "cursefall:chaotic_gloves": "25% special-item roll in Boonmaster Dungeon chests.",
});

const BOSSES = Object.freeze([
  { name: "The Mutant", hp: "400 base; scales to about 600 at 100 curses", damage: "14 melee; specials 8–20. Gains +1% damage per active curse.", summon: "Craft and use a Mutant Sigil. It is progression-gated until Curse #63.", drops: "Per-player Mutant Goodie Bag: 10–15 Mutant Cores, Mutant Blade, Mutant Mace, 15 enchanted golden apples.", notes: "Defeating it awakens the Overworld, unlocks Ancient Boon Dungeons, and enables Ascended Raids." },
  { name: "Astraeus", hp: "800", damage: "12 melee; lasers 9, orbs 8, shockwaves 15–21, falling planet 22.", summon: "Use a Celestial Sigil.", drops: "Per-player Astraeus Goodie Bag: Helion's Blade, Shield of the Cosmos, Space Gun, 12 Cosmic Crystals.", notes: "At convergence, Helion and Lunaris must be defeated before Astraeus can be harmed again." },
  { name: "Helion", hp: "300", damage: "15 melee; fireball 11; dash/slash shockwaves 11–15.", summon: "Summoned by Astraeus during Celestial Convergence.", drops: "No separate Goodie Bag; defeating Helion helps break Astraeus's shield.", notes: "Solar melee herald with fire volleys and lunges." },
  { name: "Lunaris", hp: "260", damage: "7 melee; celestial laser 9.", summon: "Summoned by Astraeus during Celestial Convergence.", drops: "No separate Goodie Bag; defeating Lunaris helps break Astraeus's shield.", notes: "Lunar ranged herald that pressures the arena with lasers." },
  { name: "Boonmaster", hp: "650", damage: "18 melee; head laser 9; jump 22; balance shockwave 18.", summon: "Found at the bottom of an Ancient Boon Dungeon, or refought with a Boonmaster Sigil.", drops: "Per-player Boonmaster Goodie Bag: Boonmaster Head, wearable Hat, 10–12 Doubloons.", notes: "At half health its head detaches to fire lasers while the body telegraphs jump slams." },
  { name: "Pillager Hulkguard", hp: "280", damage: "26 melee; mace shockwave 12.", summon: "Appears in high-tier Ascended Raids after the Mutant is defeated.", drops: "Raid loot; no dedicated Goodie Bag.", notes: "Heavy amphibious raid miniboss with extreme knockback resistance." },
  { name: "Pillager Commando", hp: "420", damage: "16 melee; close pulse 12; ranged arrows use raid tuning.", summon: "Tier 7–8 Ascended Raid captain.", drops: "Raid loot; no dedicated Goodie Bag.", notes: "Calls reinforcements below half health." },
  { name: "Pillager King", hp: "900", damage: "24 melee; royal shockwave 14; ranged arrows use raid tuning.", summon: "Final wave of a Tier 8 Ascended Raid.", drops: "Raid loot; no dedicated Goodie Bag.", notes: "Summons four royal guards every two minutes." },
  { name: "The Wither", hp: "600 normally; 1,800 while Curse #79 is active", damage: "Vanilla skull damage by difficulty; Soul Lance 10; Black Surge 11.", summon: "Build the vanilla Wither structure.", drops: "Per-player Wither Goodie Bag: 10 Netherite Ingots, Wither Cannon, Wither Emblem.", notes: "The emblem grants Wither immunity and doubles player damage in the Nether." },
  { name: "Ender Dragon", hp: "200 normally; 600 while Curse #58 is active", damage: "3 contact; Rift Orb 8; Rift Bloom 12; Void Dive 18.", summon: "Enter the End, or respawn it with End Crystals.", drops: "Per-player Dragon Goodie Bag: Dragon Cannon, 32 Diamonds, Ender Dragon Emblem.", notes: "The emblem lets its wearer walk safely over the End void in Survival." },
  { name: "Cursefall, Fallen Beholder", hp: "Phase 1: 900; Phase 2: 3,200; Phase 3: 5,200. Total: 9,300.", damage: "P1: daggers 14, dash 30, slam 38. P2: orbs 8, block 22, beam 22/tick, slam 55. P3: storm 8–14, eyes 18/tick, arm 70, planets 100.", summon: "Use a Fallen Beholder Sigil to create the arena and begin the final fight.", drops: "Per-player Cursefall Goodie Bag: Cursefall's Blade, Cursed Cannon, 16 Throwing Daggers, 25 Cursed Apples.", notes: "Three continuous phases. Phase 3 is stationary in the arena center and periodically summons another boss." },
]);

const PROGRESSION = Object.freeze([
  ["1. First Days", "Each Minecraft day, one online player is chosen to select 1 of 3 permanent curses. Prepare food, shelter, ranged weapons, milk, and escape routes before the curse stack becomes severe."],
  ["2. Rings & Accessories", "Every player receives a Ring Pouch. Use a ring to equip it, or use the pouch to manage one ring slot and three accessory slots. Craft early Overworld rings, then combine realm rings as materials improve."],
  ["3. Nether & End", "Build Nether rings and defeat the Wither for its per-player Goodie Bag. Progress through End rings and defeat the Dragon for its cannon, diamonds, and void-walking emblem."],
  ["4. The Mutant", "Advance the daily curse cycle until the Mutant becomes available, craft its sigil, and prepare for a boss that scales with every active curse. Its defeat permanently strengthens the Overworld but unlocks the next progression layer."],
  ["5. Awakened World", "After the Mutant, Ancient Boon Dungeons begin appearing in jungles and Tier 6–8 Ascended Raids can occur. Dungeon chests contain current high-tier loot plus Rubber Ducks, Chaotic Gloves, and Ancient Bows."],
  ["6. Boonmaster", "Descend the dungeon's stair-linked levels, loot the rooms, and defeat the Boonmaster. Its craftable sigil allows rematches inside the dungeon."],
  ["7. Celestial Gear", "Use the dungeon and boss materials to craft a Celestial Sigil. Defeat Astraeus and both heralds to obtain the Space Gun, Helion's Blade, Shield of the Cosmos, and Cosmic Crystals. Craft a Cosmic Heart from an Iron Heart surrounded by 8 Cosmic Crystals."],
  ["8. Ten-Day Covenant", "Defeat the Boonmaster and activate all 100 curses. Then, for 10 Minecraft days, one player chooses 1 of 3 permanent boons each day. Every boon is powerful but adds a new danger."],
  ["9. Final Sigil", "Craft the Fallen Beholder Sigil with 1 Doubloon, 1 Mutant Core, 1 Cosmic Crystal, and 6 Netherite Ingots. Use it only when the server is ready: it creates the final arena and starts Cursefall's three-phase battle."],
  ["10. Multiplayer Rewards", "Major bosses drop one Goodie Bag for every online player: one player means one bag, two players means two bags, and so on. Open your bag to receive that boss's complete reward set."],
]);

const open = new Set();
const safe = fn => { try { return fn(); } catch (error) { console.warn(`[Cursefall Guides] ${error}`); } };

async function show(player, form) {
  if (open.has(player.id)) return undefined;
  open.add(player.id);
  try { return await form.show(player); }
  catch (error) { if (error?.name !== "FormRejectError") console.warn(`[Cursefall Guides] ${error}`); }
  finally { open.delete(player.id); }
}

async function detail(player, title, body, back) {
  const result = await show(player, new ActionFormData().title(title).body(body).button("§7Back"));
  if (result && !result.canceled) system.run(() => void back());
}

async function pagedEntries(player, title, entries, render, page = 0, pageSize = 8) {
  const pages = Math.max(1, Math.ceil(entries.length / pageSize));
  page = Math.max(0, Math.min(page, pages - 1));
  const visible = entries.slice(page * pageSize, page * pageSize + pageSize);
  const form = new ActionFormData().title(`${title} §8(${page + 1}/${pages})`).body(`Choose an entry for complete information.`);
  visible.forEach(entry => form.button(render(entry).button));
  if (page > 0) form.button("§7Previous Page");
  if (page + 1 < pages) form.button("§7Next Page");
  form.button("§8Close");
  const response = await show(player, form);
  if (!response || response.canceled || response.selection === undefined) return;
  let index = response.selection;
  if (index < visible.length) {
    const entry = visible[index], view = render(entry);
    return void detail(player, view.title, view.body, () => pagedEntries(player, title, entries, render, page, pageSize));
  }
  index -= visible.length;
  if (page > 0) { if (index === 0) return void pagedEntries(player, title, entries, render, page - 1, pageSize); index--; }
  if (page + 1 < pages && index === 0) return void pagedEntries(player, title, entries, render, page + 1, pageSize);
}

function acquisition(id) { return GUIDE_RECIPES[id] ? `§6Crafting§r\n${GUIDE_RECIPES[id]}` : `§6Acquisition§r\n${ACQUISITION[id] ?? "Special loot or progression reward; not directly craftable."}`; }
function gearView([id, data]) { return { button: `§d${data.name}\n§8${GUIDE_RECIPES[id] ? "Craftable" : "Loot / reward"}`, title: `§5${data.name}`, body: `§dEffect§r\n${data.lore}\n\n${acquisition(id)}` }; }
function numberedView(kind, color) { return entry => ({ button: `${color}#${entry[0]} ${entry[1]}`, title: `${color}${kind} #${entry[0]}: ${entry[1]}`, body: entry[2] }); }

async function accessoryGuide(player) {
  const form = new ActionFormData().title("§2Accessories & Crafting").body("Effects, exact crafting patterns, and loot sources. Rings use one ring slot; accessories use three separate slots in the Ring Pouch.")
    .button("§aRings\n§828 entries").button("§dAccessories\n§813 entries").button("§5How Equipment Slots Work").button("§8Close");
  const response = await show(player, form); if (!response || response.canceled) return;
  if (response.selection === 0) void pagedEntries(player, "§2Ring Crafting", Object.entries(RINGS), gearView);
  else if (response.selection === 1) void pagedEntries(player, "§5Accessories", Object.entries(ACCESSORIES), gearView);
  else if (response.selection === 2) void detail(player, "§5Ring Pouch", "Use a ring directly to equip it. Use an accessory directly to place it in one of three accessory slots. Use the Ring Pouch to inspect stats, swap gear, or unequip items. Only equipped effects are active.", () => accessoryGuide(player));
}

async function bossGuide(player) {
  void pagedEntries(player, "§4Boss Compendium", BOSSES, boss => ({ button: `§c${boss.name}\n§8HP: ${boss.hp.split(";")[0]}`, title: `§4${boss.name}`, body: `§cHealth§r\n${boss.hp}\n\n§6Damage§r\n${boss.damage}\n\n§bHow to Encounter§r\n${boss.summon}\n\n§aDrops§r\n${boss.drops}\n\n§dFight Notes§r\n${boss.notes}` }), 0, 6);
}

async function curseBoonGuide(player, curses) {
  const form = new ActionFormData().title("§5Curses & Boons").body("The world first accumulates 100 permanent curses. After the Boonmaster falls and every curse is active, the ten-day Boon covenant begins.")
    .button("§cAll 100 Curses").button("§aAll 10 Boons").button("§eHow Daily Choices Work").button("§8Close");
  const response = await show(player, form); if (!response || response.canceled) return;
  if (response.selection === 0) void pagedEntries(player, "§4Curse Codex", curses, numberedView("Curse", "§c"), 0, 10);
  else if (response.selection === 1) void pagedEntries(player, "§2Boon Covenant", BOONS, numberedView("Boon", "§a"), 0, 10);
  else if (response.selection === 2) void detail(player, "§eDaily Choices", "Once per Minecraft day, one online player is randomly chosen and offered 3 unselected curses. Their choice becomes permanent for the world.\n\nAfter the Boonmaster is defeated and all 100 curses are active, the same 3-choice system awards one permanent boon per day for 10 days. Every boon includes a benefit and a drawback.", () => curseBoonGuide(player, curses));
}

async function progressionGuide(player) {
  void pagedEntries(player, "§3Player Progression", PROGRESSION, chapter => ({ button: `§b${chapter[0]}`, title: `§3${chapter[0]}`, body: chapter[1] }), 0, 10);
}

export function installGuideBookSystem({ curses = [] } = {}) {
  world.afterEvents.itemUse.subscribe(event => {
    const type = BOOKS[event.itemStack?.typeId];
    if (!type || event.source?.typeId !== "minecraft:player") return;
    system.run(() => safe(() => {
      if (type === "accessories") void accessoryGuide(event.source);
      else if (type === "bosses") void bossGuide(event.source);
      else if (type === "curses") void curseBoonGuide(event.source, curses);
      else void progressionGuide(event.source);
    }));
  });
}
