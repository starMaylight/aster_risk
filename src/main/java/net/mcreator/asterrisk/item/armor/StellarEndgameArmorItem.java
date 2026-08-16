package net.mcreator.asterrisk.item.armor;

import net.mcreator.asterrisk.mana.LunarManaCapability;
import net.mcreator.asterrisk.util.TooltipHelper;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;

import javax.annotation.Nullable;
import java.util.List;

/**
 * Stellar Endgame Armor - 星光セット（最終装備）
 */
public class StellarEndgameArmorItem extends ArmorItem {
    
    private static final StellarEndgameArmorMaterial MATERIAL = new StellarEndgameArmorMaterial();
    
    public StellarEndgameArmorItem(Type type, Properties properties) {
        super(MATERIAL, type, properties.fireResistant());
    }
    
    private static final EquipmentSlot[] ARMOR_SLOTS = {
        EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET
    };

    /**
     * 装備中のスロットにある部位だけに効果を適用する。
     *
     * 以前は inventoryTick から呼んでいたが、Inventory#tick はメインインベントリの
     * 36スロットしか回さないため、着用中の防具には一度も届かず、逆に「持っているだけ」の
     * 防具に部位効果が乗っていた。ArmorSetBonusHandler の毎tick処理から呼ぶ。
     */
    public static void applyEquippedEffects(Player player) {
        int pieces = 0;
        for (EquipmentSlot slot : ARMOR_SLOTS) {
            if (player.getItemBySlot(slot).getItem() instanceof StellarEndgameArmorItem armor) {
                armor.applyPieceBonus(player);
                pieces++;
            }
        }
        if (pieces == ARMOR_SLOTS.length) {
            applyFullSetBonus(player);
        }
    }

    /**
     * 星霊セットをフル装備しているか（着用スロットのみを見る）
     */
    public static boolean hasFullSet(Player player) {
        for (EquipmentSlot slot : ARMOR_SLOTS) {
            if (!(player.getItemBySlot(slot).getItem() instanceof StellarEndgameArmorItem)) {
                return false;
            }
        }
        return true;
    }

    private static void applyFullSetBonus(Player player) {
        // フルセットボーナス：発光効果
        player.addEffect(new MobEffectInstance(MobEffects.GLOWING, 40, 0, false, false));

        // マナ回復ボーナス
        if (player.tickCount % 20 == 0) {
            LunarManaCapability.get(player).ifPresent(mana -> {
                mana.addMana(2); // 追加回復
            });
        }
    }

    private void applyPieceBonus(Player player) {
        switch (this.type) {
            case HELMET -> {
                // マナ回復UP（毎秒追加回復）
                if (player.tickCount % 40 == 0) {
                    LunarManaCapability.get(player).ifPresent(mana -> {
                        mana.addMana(1);
                    });
                }
            }
            case CHESTPLATE -> {
                // 被ダメージでマナ回復はhurt時に処理
            }
            case LEGGINGS -> {
                // ジャンプブースト
                player.addEffect(new MobEffectInstance(MobEffects.JUMP, 40, 1, false, false));
            }
            case BOOTS -> {
                // 水上歩行
                if (player.isInWater() && !player.isUnderWater()) {
                    player.setDeltaMovement(player.getDeltaMovement().add(0, 0.04, 0));
                }
            }
        }
    }
    
    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
        super.appendHoverText(stack, level, tooltip, flag);
        TooltipHelper.addBlank(tooltip);
        TooltipHelper.addHeader(tooltip, ChatFormatting.GOLD, "tooltip.aster_risk.stellar_endgame.header");
        switch (this.type) {
            case HELMET -> TooltipHelper.addStat(tooltip, ChatFormatting.YELLOW, "tooltip.aster_risk.stellar_endgame.bonus_helmet");
            case CHESTPLATE -> TooltipHelper.addStat(tooltip, ChatFormatting.YELLOW, "tooltip.aster_risk.stellar_endgame.bonus_chestplate");
            case LEGGINGS -> TooltipHelper.addStat(tooltip, ChatFormatting.YELLOW, "tooltip.aster_risk.stellar_endgame.bonus_leggings");
            case BOOTS -> TooltipHelper.addStat(tooltip, ChatFormatting.YELLOW, "tooltip.aster_risk.stellar_endgame.bonus_boots");
        }
        TooltipHelper.addDescription(tooltip, "tooltip.aster_risk.stellar_endgame.set_bonus");
        TooltipHelper.addDescription(tooltip, "tooltip.aster_risk.stellar_endgame.set_stellar");
        TooltipHelper.addDescription(tooltip, "tooltip.aster_risk.stellar_endgame.set_void");
    }
    
    @Override
    public boolean isFoil(ItemStack stack) {
        return true;
    }
}
