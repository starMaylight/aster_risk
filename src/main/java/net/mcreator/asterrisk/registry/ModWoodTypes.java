package net.mcreator.asterrisk.registry;

import net.mcreator.asterrisk.AsterRiskMod;
import net.minecraft.client.renderer.Sheets;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.state.properties.WoodType;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

/**
 * 月の木材用の BlockSetType / WoodType 登録。
 *
 * ドア・トラップドア・ボタン・感圧板の効果音と、
 * 看板のテクスチャ解決に使われる。
 *
 * これらはレジストリではなく静的マップへの登録なので、
 * ブロック生成より前にクラスがロードされている必要がある。
 */
public class ModWoodTypes {

    /** 月の木材のブロックセット（音・開閉挙動） */
    public static final BlockSetType LUNAR_SET =
        BlockSetType.register(new BlockSetType(AsterRiskMod.MODID + ":lunar"));

    /** 月の木材の木材種別（看板のテクスチャ解決に使用） */
    public static final WoodType LUNAR_WOOD =
        WoodType.register(new WoodType(AsterRiskMod.MODID + ":lunar", LUNAR_SET));

    /** ModBlocksの静的初期化より先にこのクラスをロードさせるためのフック */
    public static void init() {
    }

    @Mod.EventBusSubscriber(modid = AsterRiskMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
    public static class ClientRegistration {
        @SubscribeEvent
        public static void clientSetup(FMLClientSetupEvent event) {
            // 看板のアトラス用に木材種別を登録する
            event.enqueueWork(() -> Sheets.addWoodType(LUNAR_WOOD));
        }
    }
}
