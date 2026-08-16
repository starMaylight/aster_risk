package net.mcreator.asterrisk.block;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/**
 * レッドストーンのパルス（立ち上がり）で処理を開始できるBlockEntityの共通インターフェース。
 *
 * プレイヤーの右クリックを要求する機械を自動化するために使用する。
 */
public interface RedstoneActivatable {

    /**
     * レッドストーン信号の立ち上がりで呼ばれる。
     * @return 処理を開始できたらtrue
     */
    boolean activateByRedstone();

    /** 直前のtickで信号を受けていたか（立ち上がり検出用） */
    boolean wasRedstonePowered();

    void setRedstonePowered(boolean powered);

    /**
     * Blockのneighborchangedから呼ぶ共通処理。
     * 信号が無→有に変化したときだけ起動する（パルス駆動）。
     */
    static void handleNeighborChanged(Level level, BlockPos pos) {
        if (level.isClientSide()) {
            return;
        }
        BlockEntity be = level.getBlockEntity(pos);
        if (!(be instanceof RedstoneActivatable activatable)) {
            return;
        }

        boolean powered = level.hasNeighborSignal(pos);
        if (powered && !activatable.wasRedstonePowered()) {
            activatable.activateByRedstone();
        }
        activatable.setRedstonePowered(powered);
    }
}
