package net.mcreator.asterrisk.block.entity;

import net.mcreator.asterrisk.mana.BlockManaCapability;
import net.mcreator.asterrisk.registry.ModBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.common.capabilities.Capability;
import net.minecraftforge.common.util.LazyOptional;

import javax.annotation.Nonnull;
import javax.annotation.Nullable;

/**
 * マナバッテリーのBlockEntity
 * 大容量マナ貯蔵。面ごとに転送モード（入力/出力/双方向）を設定できる。
 */
public class ManaBatteryBlockEntity extends BlockEntity {

    // マナ設定
    public static final float MAX_MANA = 100000f;
    public static final float TRANSFER_RATE = 100f;

    // モード定義
    public enum TransferMode {
        INPUT_ONLY("mana_battery.aster_risk.mode.input_only", true, false),
        OUTPUT_ONLY("mana_battery.aster_risk.mode.output_only", false, true),
        BIDIRECTIONAL("mana_battery.aster_risk.mode.bidirectional", true, true);

        private final String translationKey;
        private final boolean canReceive;
        private final boolean canExtract;

        TransferMode(String translationKey, boolean canReceive, boolean canExtract) {
            this.translationKey = translationKey;
            this.canReceive = canReceive;
            this.canExtract = canExtract;
        }

        public String getTranslationKey() { return translationKey; }
        public boolean canReceive() { return canReceive; }
        public boolean canExtract() { return canExtract; }

        public TransferMode next() {
            return values()[(ordinal() + 1) % values().length];
        }
    }

    /** 面ごとの転送モード（Direction.ordinal()で参照） */
    private final TransferMode[] sideModes = new TransferMode[Direction.values().length];
    /** 面ごとのCapabilityハンドラ */
    private final LazyOptional<BlockManaCapability.IBlockMana>[] sideHandlers =
        new LazyOptional[Direction.values().length];
    /** side==null（面を指定しないアクセス）用のハンドラ。全許可扱い */
    private LazyOptional<BlockManaCapability.IBlockMana> nullSideHandler;

    private final BlockManaCapability.BlockMana manaStorage;

    public ManaBatteryBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state) {
        super(type, pos, state);
        this.manaStorage = new BlockManaCapability.BlockMana(MAX_MANA, TRANSFER_RATE, TRANSFER_RATE, true, true);
        for (Direction dir : Direction.values()) {
            sideModes[dir.ordinal()] = TransferMode.BIDIRECTIONAL;
        }
        rebuildHandlers();
    }

    /** モード変更時にCapabilityを作り直す */
    private void rebuildHandlers() {
        for (int i = 0; i < sideHandlers.length; i++) {
            if (sideHandlers[i] != null) {
                sideHandlers[i].invalidate();
            }
            final Direction dir = Direction.values()[i];
            sideHandlers[i] = LazyOptional.of(() -> new ModeAwareManaStorage(dir));
        }
        if (nullSideHandler != null) {
            nullSideHandler.invalidate();
        }
        nullSideHandler = LazyOptional.of(() -> new ModeAwareManaStorage(null));
    }

    /**
     * ファクトリメソッド
     */
    public static ManaBatteryBlockEntity create(BlockPos pos, BlockState state) {
        return new ManaBatteryBlockEntity(ModBlockEntities.MANA_BATTERY.get(), pos, state);
    }

    /**
     * 指定した面のモードを切り替える
     */
    public void cycleMode(Direction side) {
        int i = side.ordinal();
        sideModes[i] = sideModes[i].next();
        rebuildHandlers();
        syncChange();
    }

    /** 全面を同じモードに揃える */
    public void setAllModes(TransferMode mode) {
        for (int i = 0; i < sideModes.length; i++) {
            sideModes[i] = mode;
        }
        rebuildHandlers();
        syncChange();
    }

    private void syncChange() {
        setChanged();
        if (level != null && !level.isClientSide()) {
            level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), 3);
        }
    }

    public TransferMode getMode(Direction side) {
        return sideModes[side.ordinal()];
    }

    public static String getModeColor(TransferMode mode) {
        return switch (mode) {
            case INPUT_ONLY -> "§a";    // 緑
            case OUTPUT_ONLY -> "§c";   // 赤
            case BIDIRECTIONAL -> "§b"; // 水色
        };
    }

    public Component getModeDisplayName(Direction side) {
        TransferMode mode = getMode(side);
        return Component.literal(getModeColor(mode))
            .append(Component.translatable(mode.getTranslationKey()));
    }

    /** 面の表示名（上面/下面/北面…） */
    public static Component getSideDisplayName(Direction side) {
        return Component.translatable("side.aster_risk." + side.getSerializedName());
    }

    public float getMana() {
        return manaStorage.getMana();
    }

    public float getMaxMana() {
        return manaStorage.getMaxMana();
    }

    /**
     * モードに応じた発光レベル
     */
    public int getLightLevel() {
        float fillRatio = manaStorage.getMana() / manaStorage.getMaxMana();
        int baseLightLevel = (int) (fillRatio * 10);
        return Math.min(15, baseLightLevel + 3);
    }

    @Override
    protected void saveAdditional(CompoundTag tag) {
        super.saveAdditional(tag);
        tag.put("manaStorage", manaStorage.serializeNBT());
        tag.putIntArray("sideModes", modesToArray());
    }

    private int[] modesToArray() {
        int[] arr = new int[sideModes.length];
        for (int i = 0; i < sideModes.length; i++) {
            arr[i] = sideModes[i].ordinal();
        }
        return arr;
    }

    private void modesFromArray(int[] arr) {
        TransferMode[] values = TransferMode.values();
        for (int i = 0; i < sideModes.length && i < arr.length; i++) {
            if (arr[i] >= 0 && arr[i] < values.length) {
                sideModes[i] = values[arr[i]];
            }
        }
    }

    @Override
    public void load(CompoundTag tag) {
        super.load(tag);
        if (tag.contains("manaStorage")) {
            manaStorage.deserializeNBT(tag.getCompound("manaStorage"));
        }
        if (tag.contains("sideModes")) {
            modesFromArray(tag.getIntArray("sideModes"));
        } else if (tag.contains("mode")) {
            // 旧セーブデータ（全面共通モード）からの移行
            int modeOrdinal = tag.getInt("mode");
            TransferMode[] values = TransferMode.values();
            if (modeOrdinal >= 0 && modeOrdinal < values.length) {
                for (int i = 0; i < sideModes.length; i++) {
                    sideModes[i] = values[modeOrdinal];
                }
            }
        }
        rebuildHandlers();
    }

    @Override
    public CompoundTag getUpdateTag() {
        CompoundTag tag = super.getUpdateTag();
        tag.putFloat("mana", manaStorage.getMana());
        tag.putFloat("maxMana", manaStorage.getMaxMana());
        tag.putIntArray("sideModes", modesToArray());
        return tag;
    }

    @Override
    public void handleUpdateTag(CompoundTag tag) {
        super.handleUpdateTag(tag);
        if (tag.contains("mana")) {
            manaStorage.setMana(tag.getFloat("mana"));
        }
        if (tag.contains("sideModes")) {
            modesFromArray(tag.getIntArray("sideModes"));
        }
    }

    @Nullable
    @Override
    public Packet<ClientGamePacketListener> getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }

    @Nonnull
    @Override
    public <T> LazyOptional<T> getCapability(@Nonnull Capability<T> cap, @Nullable Direction side) {
        if (cap == BlockManaCapability.BLOCK_MANA) {
            if (side == null) {
                return nullSideHandler.cast();
            }
            return sideHandlers[side.ordinal()].cast();
        }
        return super.getCapability(cap, side);
    }

    @Override
    public void invalidateCaps() {
        super.invalidateCaps();
        for (LazyOptional<BlockManaCapability.IBlockMana> handler : sideHandlers) {
            if (handler != null) {
                handler.invalidate();
            }
        }
        if (nullSideHandler != null) {
            nullSideHandler.invalidate();
        }
    }

    /**
     * モードに応じてcanReceive/canExtractを制御するラッパー
     */
    private class ModeAwareManaStorage implements BlockManaCapability.IBlockMana {

        /** null = 面を指定しないアクセス（全許可） */
        @Nullable
        private final Direction side;

        ModeAwareManaStorage(@Nullable Direction side) {
            this.side = side;
        }

        private boolean allowReceive() {
            return side == null || getMode(side).canReceive();
        }

        private boolean allowExtract() {
            return side == null || getMode(side).canExtract();
        }

        @Override
        public float getMana() {
            return manaStorage.getMana();
        }

        @Override
        public void setMana(float mana) {
            manaStorage.setMana(mana);
        }

        @Override
        public float getMaxMana() {
            return manaStorage.getMaxMana();
        }

        @Override
        public void setMaxMana(float maxMana) {
            manaStorage.setMaxMana(maxMana);
        }

        @Override
        public float addMana(float amount) {
            if (!allowReceive()) return 0;
            float added = manaStorage.addMana(amount);
            if (added > 0) setChanged();
            return added;
        }

        @Override
        public float extractMana(float amount) {
            if (!allowExtract()) return 0;
            float extracted = manaStorage.extractMana(amount);
            if (extracted > 0) setChanged();
            return extracted;
        }

        @Override
        public boolean canReceive() {
            return allowReceive() && manaStorage.getMana() < manaStorage.getMaxMana();
        }

        @Override
        public boolean canExtract() {
            return allowExtract() && manaStorage.getMana() > 0;
        }

        @Override
        public float getReceiveRate() {
            return manaStorage.getReceiveRate();
        }

        @Override
        public float getExtractRate() {
            return manaStorage.getExtractRate();
        }

        @Override
        public CompoundTag serializeNBT() {
            return manaStorage.serializeNBT();
        }

        @Override
        public void deserializeNBT(CompoundTag tag) {
            manaStorage.deserializeNBT(tag);
        }
    }
}
