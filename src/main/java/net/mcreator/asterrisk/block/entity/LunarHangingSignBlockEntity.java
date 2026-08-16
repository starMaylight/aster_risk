package net.mcreator.asterrisk.block.entity;

import net.mcreator.asterrisk.registry.ModBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.entity.HangingSignBlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/**
 * 月の吊り看板のBlockEntity。
 * 自前で登録した BlockEntityType を使うためのサブクラス。
 */
public class LunarHangingSignBlockEntity extends HangingSignBlockEntity {

    public LunarHangingSignBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.LUNAR_HANGING_SIGN.get(), pos, state);
    }

    @Override
    public BlockEntityType<?> getType() {
        return ModBlockEntities.LUNAR_HANGING_SIGN.get();
    }
}
