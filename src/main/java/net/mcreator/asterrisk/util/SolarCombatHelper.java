package net.mcreator.asterrisk.util;

import net.mcreator.asterrisk.compat.CuriosCompat;
import net.mcreator.asterrisk.entity.SunIncarnateEntity;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.DiggerItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ProjectileWeaponItem;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.TridentItem;

/**
 * 太陽の力による共通戦闘ロジック。
 *
 * 陽の化身（SunIncarnateEntity）、星霊の笏、太陽の剣で共有する:
 * - 装備劣化（耐久削り／削れない場合は強制ドロップ）
 * - 貫通ダメージ（最大体力を一時的に下げて体力を直接削る）
 */
public final class SolarCombatHelper {

    /** 1回の劣化で失う耐久の割合（最大耐久比） */
    private static final float DURABILITY_LOSS_RATIO = 0.1F;

    /** MAX_HEALTH属性に設定できる下限値（バニラのRangedAttribute準拠） */
    private static final float MIN_MAX_HEALTH = 1.0F;

    private SolarCombatHelper() {
    }

    // ===== 装備劣化 =====

    /**
     * 全装備スロットの耐久値を最大値の10%分減らす。
     * 耐久値を持たない防具・武器（Unbreakable含む）は装備から外してその場にドロップさせる。
     *
     * @param attacker 演出音の発生源（nullならターゲット自身の位置で鳴らす）
     */
    public static void degradeEquipment(LivingEntity target, LivingEntity attacker) {
        if (target instanceof Player player && (player.isCreative() || player.isSpectator())) {
            return;
        }

        boolean droppedAny = false;

        for (EquipmentSlot slot : EquipmentSlot.values()) {
            ItemStack stack = target.getItemBySlot(slot);
            if (stack.isEmpty()) continue;

            if (stack.isDamageableItem()) {
                int loss = Math.max(1, (int) (stack.getMaxDamage() * DURABILITY_LOSS_RATIO));
                stack.hurtAndBreak(loss, target, e -> e.broadcastBreakEvent(slot));
            } else if (isArmorOrWeapon(stack, slot)) {
                // 耐久値を持たない防具・武器は強制的に装備解除してその場にドロップ
                ItemStack dropped = stack.copy();
                target.setItemSlot(slot, ItemStack.EMPTY);
                target.spawnAtLocation(dropped);
                droppedAny = true;
            }
        }

        // Curiosスロットの装飾品も同様に強制ドロップ（Curios未導入時は何もしない）
        for (ItemStack curio : CuriosCompat.extractAll(target)) {
            if (curio.isEmpty()) continue;
            target.spawnAtLocation(curio);
            droppedAny = true;
        }

        if (droppedAny) {
            SoundSource source = attacker != null ? attacker.getSoundSource() : target.getSoundSource();
            target.level().playSound(null, target.blockPosition(),
                SoundEvents.ITEM_BREAK, source, 1.0F, 0.7F);
        }
    }

    /** 劣化・ドロップ対象（防具または武器）かどうかの判定 */
    public static boolean isArmorOrWeapon(ItemStack stack, EquipmentSlot slot) {
        // 防具スロットに装備している物は防具とみなす
        if (slot.isArmor()) {
            return true;
        }
        Item item = stack.getItem();
        if (item instanceof SwordItem || item instanceof DiggerItem
                || item instanceof TridentItem || item instanceof ProjectileWeaponItem) {
            return true;
        }
        // 攻撃力修飾子を持つアイテムも武器とみなす
        return !stack.getAttributeModifiers(slot).get(Attributes.ATTACK_DAMAGE).isEmpty();
    }

    // ===== 貫通ダメージ =====

    /**
     * 通常のダメージ処理（hurt）を通さずにSynchedEntityData上の体力を直接削る。
     *
     * 1. ターゲットの現在体力から攻撃力を引いた値を、最大体力に設定しなおす
     * 2. setHealthで上限までの回復を要求すると、下げた最大体力にクランプされて体力が切り下がる
     *    （setHealthはSynchedEntityDataのDATA_HEALTH_IDへ書き込む）
     * 3. 最大体力は下げたまま戻さない（最大体力ごと削り取る）
     *
     * これにより防具・耐性・被ダメージ上限・ダメージイベントのいずれも介さずに体力を削る。
     * 残り体力が1未満（マイナス含む）に落ちる場合は最大体力を設定できず
     * クランプで生き残ってしまうため、体力を0にして直接死亡判定を行う。
     *
     * @param fallbackSource 属性が取得できない場合や止めを刺す際に使うダメージソース
     */
    public static void dealPiercingDamage(LivingEntity target, DamageSource fallbackSource, float damage) {
        AttributeInstance maxHealthAttr = target.getAttribute(Attributes.MAX_HEALTH);
        if (maxHealthAttr == null) {
            target.hurt(fallbackSource, damage);
            return;
        }

        SunIncarnateEntity sun = target instanceof SunIncarnateEntity s ? s : null;
        if (sun != null) {
            sun.setPierced(true);
        }

        try {
            float remaining = target.getHealth() - damage;

            // マイナスに落ちた場合の修正:
            // 最大体力は1未満に設定できずクランプで生き残ってしまうため、直接死亡させる
            if (remaining < MIN_MAX_HEALTH) {
                finishOff(target, fallbackSource);
                return;
            }

            // 最大体力を下げて現在体力を強制的に切り下げる（最大値は戻さない）
            maxHealthAttr.setBaseValue(remaining);
            if (!EntityHealthAccess.setRawHealth(target, remaining)) {
                // アクセサを特定できない場合は最大体力によるクランプを利用する
                target.setHealth(Float.MAX_VALUE);
            }

            // 陽の化身には正規ダメージとして通知
            // （無敵中の巻き戻し・最大体力の改変検知の対象から除外する）
            if (sun != null) {
                sun.acceptPiercingDamage();
            }
        } finally {
            if (sun != null) {
                sun.setPierced(false);
            }
        }
    }

    /**
     * 貫通攻撃の止め処理。
     *
     * hurtは無敵時間・耐性・カスタム防御で弾かれることがあるため、
     * 体力を直接0にしてから死亡判定（die）を明示的に呼ぶ。
     * dieはドロップ・経験値・死亡メッセージを処理し、二重呼び出しは内部で無視される。
     */
    private static void finishOff(LivingEntity target, DamageSource source) {
        // 直前の被弾による無敵時間で弾かれないようにする
        target.invulnerableTime = 0;

        // SynchedEntityDataへ直接書き込む（setHealthのオーバーライド・クランプを回避）
        if (!EntityHealthAccess.setRawHealth(target, 0.0F)) {
            target.setHealth(0.0F);
        }

        if (target.getHealth() > 0.0F) {
            // 体力を0にできなかった場合のフォールバック。
            // killコマンド相当のダメージ種別で確実に死亡させる。
            target.hurt(target.damageSources().genericKill(), Float.MAX_VALUE);
            return;
        }

        // 体力0だけではドロップ・経験値が発生しないため死亡処理を明示的に呼ぶ
        target.die(source);
    }
}
