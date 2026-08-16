package net.mcreator.asterrisk.registry;

import net.mcreator.asterrisk.AsterRiskMod;
import net.mcreator.asterrisk.block.*;
import net.mcreator.asterrisk.block.entity.ObeliskEnergyType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.ButtonBlock;
import net.minecraft.world.level.block.CeilingHangingSignBlock;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.FenceBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.PressurePlateBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.StandingSignBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.WallHangingSignBlock;
import net.minecraft.world.level.block.WallSignBlock;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public class ModBlocks {

    public static final DeferredRegister<Block> REGISTRY =
        DeferredRegister.create(ForgeRegistries.BLOCKS, AsterRiskMod.MODID);

    // === 鉱石 ===
    public static final RegistryObject<Block> MOONSTONE_ORE = REGISTRY.register("moonstone_ore", () -> new MoonstoneOreBlock());
    public static final RegistryObject<Block> METEORITE_ORE = REGISTRY.register("meteorite_ore", () -> new MeteoriteOreBlock());
    public static final RegistryObject<Block> SILVER_ORE = REGISTRY.register("silver_ore", () -> new SilveroreBlock());

    // === 鉱石ブロック ===
    public static final RegistryObject<Block> MOONSTONE_BLOCK = REGISTRY.register("moonstone_block", () -> new MoonstoneblockBlock());
    public static final RegistryObject<Block> SILVER_BLOCK = REGISTRY.register("silver_block", () -> new SilverBlockBlock());
    public static final RegistryObject<Block> STARDUST_BLOCK = REGISTRY.register("stardust_block", () -> new StardustBlockBlock());
    public static final RegistryObject<Block> METEORITE_BLOCK = REGISTRY.register("meteorite_block", () -> new MeteoriteBlockBlock());

    // === 装飾ブロック ===
    public static final RegistryObject<Block> MOONSTONE_BRICKS = REGISTRY.register("moonstone_bricks", () -> new MoonstoneBricksBlock());
    public static final RegistryObject<Block> POLISHED_MOONSTONE = REGISTRY.register("polished_moonstone", () -> new PolishedMoonstoneBlock());
    public static final RegistryObject<Block> MOONSTONE_TILES = REGISTRY.register("moonstone_tiles", () -> new MoonstoneTilesBlock());
    public static final RegistryObject<Block> CRACKED_MOONSTONE_BRICKS = REGISTRY.register("cracked_moonstone_bricks", () -> new CrackedMoonstoneBricksBlock());
    public static final RegistryObject<Block> MOSSY_MOONSTONE_BRICKS = REGISTRY.register("mossy_moonstone_bricks", () -> new MossyMoonstoneBricksBlock());
    public static final RegistryObject<Block> SILVER_BRICKS = REGISTRY.register("silver_bricks", () -> new SilverBricksBlock());
    public static final RegistryObject<Block> CHISELED_MOONSTONE = REGISTRY.register("chiseled_moonstone", () -> new ChiseledMoonstoneBlock());
    public static final RegistryObject<Block> STARRY_GLASS = REGISTRY.register("starry_glass", () -> new StarryGlassBlock());
    public static final RegistryObject<Block> LUNAR_PILLAR = REGISTRY.register("lunar_pillar", () -> new LunarPillarBlock());
    public static final RegistryObject<Block> CELESTIAL_TILE = REGISTRY.register("celestial_tile", () -> new CelestialTileBlock());
    public static final RegistryObject<Block> MOONLIGHT_LANTERN = REGISTRY.register("moonlight_lantern", () -> new MoonlightLanternBlock());

    // === ルナルディメンション用ブロック ===
    public static final RegistryObject<Block> LUNARGRASS = REGISTRY.register("lunargrass", () -> new LunargrassBlock());
    public static final RegistryObject<Block> LUNARDIRT = REGISTRY.register("lunardirt", () -> new LunardirtBlock());
    public static final RegistryObject<Block> LUNARSTONE = REGISTRY.register("lunarstone", () -> new LunarstoneBlock());
    public static final RegistryObject<Block> LUNARLOG = REGISTRY.register("lunarlog", () -> new LunarlogBlock());
    public static final RegistryObject<Block> LUNARLEAVES = REGISTRY.register("lunarleaves", () -> new LunarleavesBlock());
    public static final RegistryObject<Block> LUNARPLANKS = REGISTRY.register("lunarplanks", () -> new LunarplanksBlock());
    public static final RegistryObject<Block> STARFALLSAND = REGISTRY.register("starfallsand", () -> new StarfallsandBlock());
    public static final RegistryObject<Block> ECLIPSESTONE = REGISTRY.register("eclipsestone", () -> new EclipsestoneBlock());
    public static final RegistryObject<Block> MOONWATER = REGISTRY.register("moonwater", () -> new MoonwaterBlock());
    public static final RegistryObject<Block> MOONLIGHT = REGISTRY.register("moonlight", () -> new MoonlightBlock());

    // === 機能ブロック ===
    public static final RegistryObject<Block> LUNAR_COLLECTOR = REGISTRY.register("lunar_collector", () -> new LunarCollectorBlock());
    public static final RegistryObject<Block> RESONATOR_TIER1 = REGISTRY.register("resonator_tier1", () -> ResonatorBlock.createTier1());
    public static final RegistryObject<Block> RESONATOR_TIER2 = REGISTRY.register("resonator_tier2", () -> ResonatorBlock.createTier2());
    public static final RegistryObject<Block> RESONATOR_TIER3 = REGISTRY.register("resonator_tier3", () -> ResonatorBlock.createTier3());
    public static final RegistryObject<Block> MANA_BATTERY = REGISTRY.register("mana_battery", () -> new ManaBatteryBlock());
    public static final RegistryObject<Block> MOONLIGHT_BEACON = REGISTRY.register("moonlight_beacon", () -> new MoonlightBeaconBlock());
    public static final RegistryObject<Block> LUNAR_INFUSER = REGISTRY.register("lunar_infuser", () -> new LunarInfuserBlock());
    public static final RegistryObject<Block> STAR_ANVIL = REGISTRY.register("star_anvil", () -> new StarAnvilBlock());

    // === 儀式システム ===
    public static final RegistryObject<Block> RITUAL_PEDESTAL = REGISTRY.register("ritual_pedestal", () -> new RitualPedestalBlock());
    public static final RegistryObject<Block> ALTAR_CORE = REGISTRY.register("altar_core", () -> new AltarCoreBlock());

    // === オベリスク ===
    public static final RegistryObject<Block> LUNAR_OBELISK = REGISTRY.register("lunar_obelisk",
        () -> new ObeliskBlock(Block.Properties.of().strength(3.0F, 6.0F).requiresCorrectToolForDrops().lightLevel(s -> 8).noOcclusion(), ObeliskEnergyType.LUNAR));
    public static final RegistryObject<Block> STELLAR_OBELISK = REGISTRY.register("stellar_obelisk",
        () -> new ObeliskBlock(Block.Properties.of().strength(3.0F, 6.0F).requiresCorrectToolForDrops().lightLevel(s -> 10).noOcclusion(), ObeliskEnergyType.STELLAR));
    public static final RegistryObject<Block> SOLAR_OBELISK = REGISTRY.register("solar_obelisk",
        () -> new ObeliskBlock(Block.Properties.of().strength(3.0F, 6.0F).requiresCorrectToolForDrops().lightLevel(s -> 12).noOcclusion(), ObeliskEnergyType.SOLAR));
    public static final RegistryObject<Block> VOID_OBELISK = REGISTRY.register("void_obelisk",
        () -> new ObeliskBlock(Block.Properties.of().strength(3.0F, 6.0F).requiresCorrectToolForDrops().lightLevel(s -> 4).noOcclusion(), ObeliskEnergyType.VOID));

    // === ポータル・苗木 ===
    public static final RegistryObject<Block> LUNAR_PORTAL = REGISTRY.register("lunar_portal", () -> new LunarPortalBlock());
    public static final RegistryObject<Block> LUNAR_SAPLING = REGISTRY.register("lunar_sapling", () -> new LunarSaplingBlock());

    // === ボス召喚祭壇 ===
    public static final RegistryObject<Block> ECLIPSE_ALTAR = REGISTRY.register("eclipse_altar", () -> new EclipseAltarBlock());
    public static final RegistryObject<Block> STELLAR_SPIRE_CORE = REGISTRY.register("stellar_spire_core", () -> new StellarSpireCoreBlock());

    // === 新システム: 流星召喚・月相鍛冶・錬金術 ===
    public static final RegistryObject<Block> ALCHEMICAL_CAULDRON = REGISTRY.register("alchemical_cauldron", () -> new AlchemicalCauldronBlock());
    public static final RegistryObject<Block> PHASE_ANVIL = REGISTRY.register("phase_anvil", () -> new PhaseAnvilBlock());
    public static final RegistryObject<Block> METEOR_SUMMONING = REGISTRY.register("meteor_summoning", () -> new MeteorSummoningBlock());

    // === 魔法陣クラフトシステム ===
    public static final RegistryObject<Block> RITUAL_CIRCLE = REGISTRY.register("ritual_circle",
        () -> new RitualCircleBlock(BlockBehaviour.Properties.of()
            .mapColor(MapColor.COLOR_PURPLE)
            .strength(3.0f, 6.0f)
            .sound(SoundType.STONE)
            .lightLevel(state -> 7)
            .noOcclusion()));

    public static final RegistryObject<Block> MOONLIGHT_FOCUS = REGISTRY.register("moonlight_focus",
        () -> new MoonlightFocusBlock(BlockBehaviour.Properties.of()
            .mapColor(MapColor.COLOR_LIGHT_BLUE)
            .strength(4.0f, 6.0f)
            .sound(SoundType.GLASS)
            .lightLevel(state -> 10)
            .noOcclusion()));

    public static final RegistryObject<Block> FOCUS_CHAMBER_CORE = REGISTRY.register("focus_chamber_core",
        () -> new FocusChamberCoreBlock(BlockBehaviour.Properties.of()
            .mapColor(MapColor.COLOR_CYAN)
            .strength(5.0f, 8.0f)
            .sound(SoundType.METAL)
            .lightLevel(state -> 5)
            .noOcclusion()));

    public static final RegistryObject<Block> CELESTIAL_ENCHANTING_TABLE = REGISTRY.register("celestial_enchanting_table",
        () -> new CelestialEnchantingTableBlock(BlockBehaviour.Properties.of()
            .mapColor(MapColor.COLOR_PURPLE)
            .strength(5.0f, 1200.0f)
            .sound(SoundType.STONE)
            .lightLevel(state -> 12)
            .noOcclusion()));


    // ==========================================================
    // === バリエーション（バニラの石材/木材ファミリー準拠） ===
    // ==========================================================

    static {
        // BlockSetType / WoodType を先に登録しておく
        ModWoodTypes.init();
    }

    /** 隕鉄ブロックの共通特性 */
    private static BlockBehaviour.Properties meteoriteProps() {
        return BlockBehaviour.Properties.of()
            .mapColor(MapColor.COLOR_BROWN)
            .sound(SoundType.METAL)
            .requiresCorrectToolForDrops()
            .strength(5.0f, 12.0f);
    }

    /** 銀ブロックの共通特性 */
    private static BlockBehaviour.Properties silverProps() {
        return BlockBehaviour.Properties.of()
            .mapColor(MapColor.METAL)
            .sound(SoundType.METAL)
            .requiresCorrectToolForDrops()
            .strength(4.0f, 8.0f);
    }

    /** 月の木材の共通特性 */
    private static BlockBehaviour.Properties lunarWoodProps() {
        return BlockBehaviour.Properties.of()
            .mapColor(MapColor.COLOR_LIGHT_BLUE)
            .sound(SoundType.WOOD)
            .ignitedByLava()
            .strength(2.0f, 3.0f);
    }

    // === 隕鉄（石材系: 階段/ハーフ/塀/ボタン/感圧板） ===
    public static final RegistryObject<Block> METEORITE_STAIRS = REGISTRY.register("meteorite_stairs",
        () -> new StairBlock(() -> METEORITE_BLOCK.get().defaultBlockState(), meteoriteProps()));
    public static final RegistryObject<Block> METEORITE_SLAB = REGISTRY.register("meteorite_slab",
        () -> new SlabBlock(meteoriteProps()));
    public static final RegistryObject<Block> METEORITE_WALL = REGISTRY.register("meteorite_wall",
        () -> new WallBlock(meteoriteProps()));
    public static final RegistryObject<Block> METEORITE_BUTTON = REGISTRY.register("meteorite_button",
        () -> new ButtonBlock(BlockBehaviour.Properties.of().noCollission().strength(0.5f).sound(SoundType.METAL),
            BlockSetType.STONE, 20, false));
    public static final RegistryObject<Block> METEORITE_PRESSURE_PLATE = REGISTRY.register("meteorite_pressure_plate",
        () -> new PressurePlateBlock(PressurePlateBlock.Sensitivity.MOBS,
            meteoriteProps().noCollission().strength(0.5f), BlockSetType.STONE));

    // === 銀（石材系） ===
    public static final RegistryObject<Block> SILVER_STAIRS = REGISTRY.register("silver_stairs",
        () -> new StairBlock(() -> SILVER_BLOCK.get().defaultBlockState(), silverProps()));
    public static final RegistryObject<Block> SILVER_SLAB = REGISTRY.register("silver_slab",
        () -> new SlabBlock(silverProps()));
    public static final RegistryObject<Block> SILVER_WALL = REGISTRY.register("silver_wall",
        () -> new WallBlock(silverProps()));
    public static final RegistryObject<Block> SILVER_BUTTON = REGISTRY.register("silver_button",
        () -> new ButtonBlock(BlockBehaviour.Properties.of().noCollission().strength(0.5f).sound(SoundType.METAL),
            BlockSetType.STONE, 20, false));
    public static final RegistryObject<Block> SILVER_PRESSURE_PLATE = REGISTRY.register("silver_pressure_plate",
        () -> new PressurePlateBlock(PressurePlateBlock.Sensitivity.MOBS,
            silverProps().noCollission().strength(0.5f), BlockSetType.STONE));

    // === 月の木材（木材系） ===
    public static final RegistryObject<Block> LUNAR_STAIRS = REGISTRY.register("lunar_stairs",
        () -> new StairBlock(() -> LUNARPLANKS.get().defaultBlockState(), lunarWoodProps()));
    public static final RegistryObject<Block> LUNAR_SLAB = REGISTRY.register("lunar_slab",
        () -> new SlabBlock(lunarWoodProps()));
    public static final RegistryObject<Block> LUNAR_FENCE = REGISTRY.register("lunar_fence",
        () -> new FenceBlock(lunarWoodProps()));
    public static final RegistryObject<Block> LUNAR_FENCE_GATE = REGISTRY.register("lunar_fence_gate",
        () -> new FenceGateBlock(lunarWoodProps(), ModWoodTypes.LUNAR_WOOD));
    public static final RegistryObject<Block> LUNAR_DOOR = REGISTRY.register("lunar_door",
        () -> new DoorBlock(lunarWoodProps().noOcclusion().pushReaction(PushReaction.DESTROY),
            ModWoodTypes.LUNAR_SET));
    public static final RegistryObject<Block> LUNAR_TRAPDOOR = REGISTRY.register("lunar_trapdoor",
        () -> new TrapDoorBlock(lunarWoodProps().noOcclusion().isValidSpawn((s, g, p, e) -> false),
            ModWoodTypes.LUNAR_SET));
    public static final RegistryObject<Block> LUNAR_BUTTON = REGISTRY.register("lunar_button",
        () -> new ButtonBlock(BlockBehaviour.Properties.of().noCollission().strength(0.5f).sound(SoundType.WOOD),
            ModWoodTypes.LUNAR_SET, 30, true));
    public static final RegistryObject<Block> LUNAR_PRESSURE_PLATE = REGISTRY.register("lunar_pressure_plate",
        () -> new PressurePlateBlock(PressurePlateBlock.Sensitivity.EVERYTHING,
            lunarWoodProps().noCollission().strength(0.5f), ModWoodTypes.LUNAR_SET));

    // === 月の木材の看板 ===
    public static final RegistryObject<Block> LUNAR_SIGN = REGISTRY.register("lunar_sign",
        () -> new LunarSignBlocks.Standing(lunarWoodProps().noCollission().strength(1.0f),
            ModWoodTypes.LUNAR_WOOD));
    public static final RegistryObject<Block> LUNAR_WALL_SIGN = REGISTRY.register("lunar_wall_sign",
        () -> new LunarSignBlocks.Wall(lunarWoodProps().noCollission().strength(1.0f)
            .lootFrom(LUNAR_SIGN), ModWoodTypes.LUNAR_WOOD));
    public static final RegistryObject<Block> LUNAR_HANGING_SIGN = REGISTRY.register("lunar_hanging_sign",
        () -> new LunarSignBlocks.CeilingHanging(lunarWoodProps().noCollission().strength(1.0f),
            ModWoodTypes.LUNAR_WOOD));
    public static final RegistryObject<Block> LUNAR_WALL_HANGING_SIGN = REGISTRY.register("lunar_wall_hanging_sign",
        () -> new LunarSignBlocks.WallHanging(lunarWoodProps().noCollission().strength(1.0f)
            .lootFrom(LUNAR_HANGING_SIGN), ModWoodTypes.LUNAR_WOOD));


    // ==========================================================
    // === 石材ファミリー（蝕石 / 月の石）と砂ファミリー（流星砂） ===
    // ==========================================================

    private static BlockBehaviour.Properties eclipseProps() {
        return BlockBehaviour.Properties.of()
            .mapColor(MapColor.COLOR_BLACK)
            .sound(SoundType.DEEPSLATE)
            .requiresCorrectToolForDrops()
            .strength(3.0f, 9.0f);
    }

    private static BlockBehaviour.Properties lunarStoneProps() {
        return BlockBehaviour.Properties.of()
            .mapColor(MapColor.COLOR_LIGHT_GRAY)
            .sound(SoundType.STONE)
            .requiresCorrectToolForDrops()
            .strength(1.5f, 6.0f);
    }

    private static BlockBehaviour.Properties starfallSandstoneProps() {
        return BlockBehaviour.Properties.of()
            .mapColor(MapColor.SAND)
            .sound(SoundType.STONE)
            .requiresCorrectToolForDrops()
            .strength(0.8f);
    }

    // --- eclipsestone ---
    public static final RegistryObject<Block> POLISHED_ECLIPSESTONE = REGISTRY.register("polished_eclipsestone",
        () -> new Block(eclipseProps()));
    public static final RegistryObject<Block> ECLIPSESTONE_BRICKS = REGISTRY.register("eclipsestone_bricks",
        () -> new Block(eclipseProps()));
    public static final RegistryObject<Block> CRACKED_ECLIPSESTONE_BRICKS = REGISTRY.register("cracked_eclipsestone_bricks",
        () -> new Block(eclipseProps()));
    public static final RegistryObject<Block> ECLIPSESTONE_TILES = REGISTRY.register("eclipsestone_tiles",
        () -> new Block(eclipseProps()));
    public static final RegistryObject<Block> CRACKED_ECLIPSESTONE_TILES = REGISTRY.register("cracked_eclipsestone_tiles",
        () -> new Block(eclipseProps()));
    public static final RegistryObject<Block> CHISELED_ECLIPSESTONE = REGISTRY.register("chiseled_eclipsestone",
        () -> new Block(eclipseProps()));
    public static final RegistryObject<Block> ECLIPSESTONE_STAIRS = REGISTRY.register("eclipsestone_stairs",
        () -> new StairBlock(() -> ECLIPSESTONE.get().defaultBlockState(), eclipseProps()));
    public static final RegistryObject<Block> ECLIPSESTONE_SLAB = REGISTRY.register("eclipsestone_slab",
        () -> new SlabBlock(eclipseProps()));
    public static final RegistryObject<Block> ECLIPSESTONE_WALL = REGISTRY.register("eclipsestone_wall",
        () -> new WallBlock(eclipseProps()));
    public static final RegistryObject<Block> POLISHED_ECLIPSESTONE_STAIRS = REGISTRY.register("polished_eclipsestone_stairs",
        () -> new StairBlock(() -> POLISHED_ECLIPSESTONE.get().defaultBlockState(), eclipseProps()));
    public static final RegistryObject<Block> POLISHED_ECLIPSESTONE_SLAB = REGISTRY.register("polished_eclipsestone_slab",
        () -> new SlabBlock(eclipseProps()));
    public static final RegistryObject<Block> POLISHED_ECLIPSESTONE_WALL = REGISTRY.register("polished_eclipsestone_wall",
        () -> new WallBlock(eclipseProps()));
    public static final RegistryObject<Block> ECLIPSESTONE_BRICKS_STAIRS = REGISTRY.register("eclipsestone_bricks_stairs",
        () -> new StairBlock(() -> ECLIPSESTONE_BRICKS.get().defaultBlockState(), eclipseProps()));
    public static final RegistryObject<Block> ECLIPSESTONE_BRICKS_SLAB = REGISTRY.register("eclipsestone_bricks_slab",
        () -> new SlabBlock(eclipseProps()));
    public static final RegistryObject<Block> ECLIPSESTONE_BRICKS_WALL = REGISTRY.register("eclipsestone_bricks_wall",
        () -> new WallBlock(eclipseProps()));
    public static final RegistryObject<Block> ECLIPSESTONE_TILES_STAIRS = REGISTRY.register("eclipsestone_tiles_stairs",
        () -> new StairBlock(() -> ECLIPSESTONE_TILES.get().defaultBlockState(), eclipseProps()));
    public static final RegistryObject<Block> ECLIPSESTONE_TILES_SLAB = REGISTRY.register("eclipsestone_tiles_slab",
        () -> new SlabBlock(eclipseProps()));
    public static final RegistryObject<Block> ECLIPSESTONE_TILES_WALL = REGISTRY.register("eclipsestone_tiles_wall",
        () -> new WallBlock(eclipseProps()));
    public static final RegistryObject<Block> ECLIPSESTONE_BUTTON = REGISTRY.register("eclipsestone_button",
        () -> new ButtonBlock(BlockBehaviour.Properties.of().noCollission().strength(0.5f).sound(SoundType.STONE),
            BlockSetType.STONE, 20, false));
    public static final RegistryObject<Block> ECLIPSESTONE_PRESSURE_PLATE = REGISTRY.register("eclipsestone_pressure_plate",
        () -> new PressurePlateBlock(PressurePlateBlock.Sensitivity.MOBS,
            eclipseProps().noCollission().strength(0.5f), BlockSetType.STONE));
    // --- lunarstone ---
    public static final RegistryObject<Block> POLISHED_LUNARSTONE = REGISTRY.register("polished_lunarstone",
        () -> new Block(lunarStoneProps()));
    public static final RegistryObject<Block> LUNARSTONE_BRICKS = REGISTRY.register("lunarstone_bricks",
        () -> new Block(lunarStoneProps()));
    public static final RegistryObject<Block> CRACKED_LUNARSTONE_BRICKS = REGISTRY.register("cracked_lunarstone_bricks",
        () -> new Block(lunarStoneProps()));
    public static final RegistryObject<Block> LUNARSTONE_TILES = REGISTRY.register("lunarstone_tiles",
        () -> new Block(lunarStoneProps()));
    public static final RegistryObject<Block> CRACKED_LUNARSTONE_TILES = REGISTRY.register("cracked_lunarstone_tiles",
        () -> new Block(lunarStoneProps()));
    public static final RegistryObject<Block> CHISELED_LUNARSTONE = REGISTRY.register("chiseled_lunarstone",
        () -> new Block(lunarStoneProps()));
    public static final RegistryObject<Block> LUNARSTONE_STAIRS = REGISTRY.register("lunarstone_stairs",
        () -> new StairBlock(() -> LUNARSTONE.get().defaultBlockState(), lunarStoneProps()));
    public static final RegistryObject<Block> LUNARSTONE_SLAB = REGISTRY.register("lunarstone_slab",
        () -> new SlabBlock(lunarStoneProps()));
    public static final RegistryObject<Block> LUNARSTONE_WALL = REGISTRY.register("lunarstone_wall",
        () -> new WallBlock(lunarStoneProps()));
    public static final RegistryObject<Block> POLISHED_LUNARSTONE_STAIRS = REGISTRY.register("polished_lunarstone_stairs",
        () -> new StairBlock(() -> POLISHED_LUNARSTONE.get().defaultBlockState(), lunarStoneProps()));
    public static final RegistryObject<Block> POLISHED_LUNARSTONE_SLAB = REGISTRY.register("polished_lunarstone_slab",
        () -> new SlabBlock(lunarStoneProps()));
    public static final RegistryObject<Block> POLISHED_LUNARSTONE_WALL = REGISTRY.register("polished_lunarstone_wall",
        () -> new WallBlock(lunarStoneProps()));
    public static final RegistryObject<Block> LUNARSTONE_BRICKS_STAIRS = REGISTRY.register("lunarstone_bricks_stairs",
        () -> new StairBlock(() -> LUNARSTONE_BRICKS.get().defaultBlockState(), lunarStoneProps()));
    public static final RegistryObject<Block> LUNARSTONE_BRICKS_SLAB = REGISTRY.register("lunarstone_bricks_slab",
        () -> new SlabBlock(lunarStoneProps()));
    public static final RegistryObject<Block> LUNARSTONE_BRICKS_WALL = REGISTRY.register("lunarstone_bricks_wall",
        () -> new WallBlock(lunarStoneProps()));
    public static final RegistryObject<Block> LUNARSTONE_TILES_STAIRS = REGISTRY.register("lunarstone_tiles_stairs",
        () -> new StairBlock(() -> LUNARSTONE_TILES.get().defaultBlockState(), lunarStoneProps()));
    public static final RegistryObject<Block> LUNARSTONE_TILES_SLAB = REGISTRY.register("lunarstone_tiles_slab",
        () -> new SlabBlock(lunarStoneProps()));
    public static final RegistryObject<Block> LUNARSTONE_TILES_WALL = REGISTRY.register("lunarstone_tiles_wall",
        () -> new WallBlock(lunarStoneProps()));
    public static final RegistryObject<Block> LUNARSTONE_BUTTON = REGISTRY.register("lunarstone_button",
        () -> new ButtonBlock(BlockBehaviour.Properties.of().noCollission().strength(0.5f).sound(SoundType.STONE),
            BlockSetType.STONE, 20, false));
    public static final RegistryObject<Block> LUNARSTONE_PRESSURE_PLATE = REGISTRY.register("lunarstone_pressure_plate",
        () -> new PressurePlateBlock(PressurePlateBlock.Sensitivity.MOBS,
            lunarStoneProps().noCollission().strength(0.5f), BlockSetType.STONE));

    // --- 流星砂（砂岩系） ---
    public static final RegistryObject<Block> STARFALL_SANDSTONE = REGISTRY.register("starfall_sandstone",
        () -> new Block(starfallSandstoneProps()));
    public static final RegistryObject<Block> CHISELED_STARFALL_SANDSTONE = REGISTRY.register("chiseled_starfall_sandstone",
        () -> new Block(starfallSandstoneProps()));
    public static final RegistryObject<Block> CUT_STARFALL_SANDSTONE = REGISTRY.register("cut_starfall_sandstone",
        () -> new Block(starfallSandstoneProps()));
    public static final RegistryObject<Block> SMOOTH_STARFALL_SANDSTONE = REGISTRY.register("smooth_starfall_sandstone",
        () -> new Block(starfallSandstoneProps().strength(2.0f, 6.0f)));

    public static final RegistryObject<Block> STARFALL_SANDSTONE_STAIRS = REGISTRY.register("starfall_sandstone_stairs",
        () -> new StairBlock(() -> STARFALL_SANDSTONE.get().defaultBlockState(), starfallSandstoneProps()));
    public static final RegistryObject<Block> STARFALL_SANDSTONE_SLAB = REGISTRY.register("starfall_sandstone_slab",
        () -> new SlabBlock(starfallSandstoneProps()));
    public static final RegistryObject<Block> STARFALL_SANDSTONE_WALL = REGISTRY.register("starfall_sandstone_wall",
        () -> new WallBlock(starfallSandstoneProps()));

    public static final RegistryObject<Block> CUT_STARFALL_SANDSTONE_SLAB = REGISTRY.register("cut_starfall_sandstone_slab",
        () -> new SlabBlock(starfallSandstoneProps()));

    public static final RegistryObject<Block> SMOOTH_STARFALL_SANDSTONE_STAIRS = REGISTRY.register("smooth_starfall_sandstone_stairs",
        () -> new StairBlock(() -> SMOOTH_STARFALL_SANDSTONE.get().defaultBlockState(),
            starfallSandstoneProps().strength(2.0f, 6.0f)));
    public static final RegistryObject<Block> SMOOTH_STARFALL_SANDSTONE_SLAB = REGISTRY.register("smooth_starfall_sandstone_slab",
        () -> new SlabBlock(starfallSandstoneProps().strength(2.0f, 6.0f)));

    public static void register(IEventBus eventBus) {
        REGISTRY.register(eventBus);
    }
}
