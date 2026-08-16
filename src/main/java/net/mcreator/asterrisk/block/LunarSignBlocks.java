package net.mcreator.asterrisk.block;

import net.mcreator.asterrisk.block.entity.LunarHangingSignBlockEntity;
import net.mcreator.asterrisk.block.entity.LunarSignBlockEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.CeilingHangingSignBlock;
import net.minecraft.world.level.block.StandingSignBlock;
import net.minecraft.world.level.block.WallHangingSignBlock;
import net.minecraft.world.level.block.WallSignBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.WoodType;

import javax.annotation.Nullable;

/**
 * 月の看板ブロック群。
 *
 * バニラの看板ブロックは newBlockEntity で BlockEntityType.SIGN 固定の
 * BlockEntity を生成するため、自前の BlockEntityType を返すよう差し替える。
 */
public final class LunarSignBlocks {

    private LunarSignBlocks() {
    }

    public static class Standing extends StandingSignBlock {
        public Standing(Properties properties, WoodType woodType) {
            super(properties, woodType);
        }

        @Nullable
        @Override
        public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
            return new LunarSignBlockEntity(pos, state);
        }
    }

    public static class Wall extends WallSignBlock {
        public Wall(Properties properties, WoodType woodType) {
            super(properties, woodType);
        }

        @Nullable
        @Override
        public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
            return new LunarSignBlockEntity(pos, state);
        }
    }

    public static class CeilingHanging extends CeilingHangingSignBlock {
        public CeilingHanging(Properties properties, WoodType woodType) {
            super(properties, woodType);
        }

        @Nullable
        @Override
        public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
            return new LunarHangingSignBlockEntity(pos, state);
        }
    }

    public static class WallHanging extends WallHangingSignBlock {
        public WallHanging(Properties properties, WoodType woodType) {
            super(properties, woodType);
        }

        @Nullable
        @Override
        public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
            return new LunarHangingSignBlockEntity(pos, state);
        }
    }
}
