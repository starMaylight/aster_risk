package net.mcreator.asterrisk.mana;

import net.minecraft.world.level.block.entity.BlockEntity;

/**
 * マナ供給先の差異を吸収する共通ヘルパー。
 *
 * modには2系統のマナ受け取りAPIが存在する:
 * 1. {@link IManaReceiver} を実装するBlockEntity
 * 2. {@link BlockManaCapability#BLOCK_MANA} Capabilityを公開するBlockEntity
 *
 * 月光の焦点はこのヘルパー経由で送るため、
 * どちらの方式でマナを要求するブロックにもリンクできる。
 */
public final class ManaTransfer {

    private ManaTransfer() {
    }

    /**
     * 対象がマナを受け取れる（＝リンク対象として有効）か判定する。
     * 満タンかどうかは問わず、「マナを要求する仕組みを持つか」で判断する。
     */
    public static boolean isManaSink(BlockEntity be) {
        if (be == null) {
            return false;
        }
        if (be instanceof IManaReceiver) {
            return true;
        }
        return be.getCapability(BlockManaCapability.BLOCK_MANA)
            .map(BlockManaCapability.IBlockMana::getMaxMana)
            .orElse(0f) > 0f;
    }

    /**
     * マナを送る。
     *
     * @return 実際に受け取られた量
     */
    public static float send(BlockEntity be, float amount) {
        if (be == null || amount <= 0f) {
            return 0f;
        }

        if (be instanceof IManaReceiver receiver) {
            if (!receiver.canReceiveMana()) {
                return 0f;
            }
            return receiver.receiveMana(amount);
        }

        return be.getCapability(BlockManaCapability.BLOCK_MANA).map(storage -> {
            if (!storage.canReceive()) {
                return 0f;
            }
            // 受け取りレートの上限を尊重する
            float rate = storage.getReceiveRate();
            float limited = rate > 0f ? Math.min(amount, rate) : amount;
            return storage.addMana(limited);
        }).orElse(0f);
    }
}
