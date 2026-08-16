package net.mcreator.asterrisk.block.entity;

import net.mcreator.asterrisk.registry.ModBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.entity.SignBlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/**
 * 月の看板のBlockEntity。
 *
 * バニラの SignBlockEntity は (BlockPos, BlockState) コンストラクタで
 * BlockEntityType.SIGN を固定で使うため、そのままだと自前で登録した
 * BlockEntityType と食い違ってセーブ／ロード時に不整合になる。
 * 専用の型を渡すサブクラスを用意して解決する。
 */
public class LunarSignBlockEntity extends SignBlockEntity {

    public LunarSignBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.LUNAR_SIGN.get(), pos, state);
    }

    @Override
    public BlockEntityType<?> getType() {
        return ModBlockEntities.LUNAR_SIGN.get();
    }
}
