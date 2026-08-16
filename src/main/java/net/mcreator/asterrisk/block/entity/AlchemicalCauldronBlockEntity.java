package net.mcreator.asterrisk.block.entity;

import net.mcreator.asterrisk.registry.ModItems;
import net.mcreator.asterrisk.mana.BlockManaCapability;
import net.mcreator.asterrisk.recipe.AlchemyRecipe;
import net.mcreator.asterrisk.recipe.ModRecipes;
import net.mcreator.asterrisk.registry.ModBlockEntities;
import net.mcreator.asterrisk.block.AlchemicalCauldronBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.mcreator.asterrisk.registry.ModParticles;
import net.mcreator.asterrisk.registry.ModSounds;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.common.capabilities.Capability;
import net.minecraftforge.common.util.LazyOptional;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.fluids.FluidStack;
import net.minecraftforge.fluids.capability.IFluidHandler;
import net.minecraftforge.items.IItemHandler;
import net.minecraftforge.items.ItemStackHandler;
import net.mcreator.asterrisk.registry.ModFluids;

import javax.annotation.Nonnull;
import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/**
 * 錬金釜のBlockEntity
 */
public class AlchemicalCauldronBlockEntity extends BlockEntity {

    public static final float MAX_MANA = 500f;
    public static final float RECEIVE_RATE = 20f;
    public static final int MAX_INGREDIENTS = 4;

    private final BlockManaCapability.BlockMana manaStorage;
    private final LazyOptional<BlockManaCapability.IBlockMana> manaHandler;

    // 材料スロット
    private final List<ItemStack> ingredients = new ArrayList<>();
    
    // 月水レベル (0.0 - 1.0)
    private float waterLevel = 0f;
    
    // 処理状態
    private int processProgress = 0;
    private int processTime = 0;
    private boolean processing = false;
    
    @Nullable
    private AlchemyRecipe currentRecipe = null;

    /** 完成品の搬出バッファ */
    private final List<ItemStack> outputBuffer = new ArrayList<>();
    private static final int MAX_OUTPUT = 8;

    /** 月水タンクの容量（1バケツ=1000mB=waterLevel 1.0） */
    public static final int TANK_CAPACITY = 1000;

    /**
     * 月水専用の流体スロット。
     * moonwater以外は受け付けない。
     */
    private final IFluidHandler fluidHandler = new IFluidHandler() {
        @Override public int getTanks() { return 1; }

        @Override public FluidStack getFluidInTank(int tank) {
            int amount = (int) (waterLevel * TANK_CAPACITY);
            return amount <= 0 ? FluidStack.EMPTY : new FluidStack(ModFluids.MOONWATER.get(), amount);
        }

        @Override public int getTankCapacity(int tank) { return TANK_CAPACITY; }

        @Override public boolean isFluidValid(int tank, FluidStack stack) {
            return stack.getFluid() == ModFluids.MOONWATER.get();
        }

        @Override public int fill(FluidStack resource, FluidAction action) {
            if (resource.isEmpty() || !isFluidValid(0, resource)) return 0;
            int current = (int) (waterLevel * TANK_CAPACITY);
            int accepted = Math.min(resource.getAmount(), TANK_CAPACITY - current);
            if (accepted <= 0) return 0;
            if (action.execute()) {
                waterLevel = Math.min(1.0f, (current + accepted) / (float) TANK_CAPACITY);
                syncChange();
            }
            return accepted;
        }

        @Override public FluidStack drain(FluidStack resource, FluidAction action) {
            if (resource.isEmpty() || !isFluidValid(0, resource)) return FluidStack.EMPTY;
            return drain(resource.getAmount(), action);
        }

        @Override public FluidStack drain(int maxDrain, FluidAction action) {
            int current = (int) (waterLevel * TANK_CAPACITY);
            int drained = Math.min(maxDrain, current);
            if (drained <= 0) return FluidStack.EMPTY;
            if (action.execute()) {
                waterLevel = Math.max(0f, (current - drained) / (float) TANK_CAPACITY);
                syncChange();
            }
            return new FluidStack(ModFluids.MOONWATER.get(), drained);
        }
    };
    private final LazyOptional<IFluidHandler> fluidHandlerOpt = LazyOptional.of(() -> fluidHandler);

    /**
     * 自動化用アイテムハンドラ。
     * スロット 0..3 = 材料投入 / 4..11 = 完成品搬出
     */
    private final IItemHandler itemHandler = new IItemHandler() {
        @Override public int getSlots() { return MAX_INGREDIENTS + MAX_OUTPUT; }

        @Override public ItemStack getStackInSlot(int slot) {
            if (slot < MAX_INGREDIENTS) {
                return slot < ingredients.size() ? ingredients.get(slot) : ItemStack.EMPTY;
            }
            int out = slot - MAX_INGREDIENTS;
            return out < outputBuffer.size() ? outputBuffer.get(out) : ItemStack.EMPTY;
        }

        @Override public ItemStack insertItem(int slot, ItemStack stack, boolean simulate) {
            if (slot >= MAX_INGREDIENTS || stack.isEmpty()) return stack;
            // 月水バケツは流体スロット経由で入れる想定だが、搬入されたら補充として扱う
            if (stack.is(ModItems.MOONWATER_BUCKET.get())) return stack;
            if (processing || ingredients.size() >= MAX_INGREDIENTS) return stack;

            if (!simulate) {
                ingredients.add(stack.copyWithCount(1));
                syncChange();
            }
            ItemStack rest = stack.copy();
            rest.shrink(1);
            return rest;
        }

        @Override public ItemStack extractItem(int slot, int amount, boolean simulate) {
            if (slot < MAX_INGREDIENTS || amount <= 0) return ItemStack.EMPTY;
            int out = slot - MAX_INGREDIENTS;
            if (out >= outputBuffer.size()) return ItemStack.EMPTY;

            ItemStack inSlot = outputBuffer.get(out);
            if (inSlot.isEmpty()) return ItemStack.EMPTY;
            int taken = Math.min(amount, inSlot.getCount());
            ItemStack result = inSlot.copy();
            result.setCount(taken);
            if (!simulate) {
                inSlot.shrink(taken);
                if (inSlot.isEmpty()) outputBuffer.remove(out);
                syncChange();
            }
            return result;
        }

        @Override public int getSlotLimit(int slot) { return slot < MAX_INGREDIENTS ? 1 : 64; }

        @Override public boolean isItemValid(int slot, ItemStack stack) {
            return slot < MAX_INGREDIENTS && !processing
                && ingredients.size() < MAX_INGREDIENTS
                && !stack.is(ModItems.MOONWATER_BUCKET.get());
        }
    };
    private final LazyOptional<IItemHandler> itemHandlerOpt = LazyOptional.of(() -> itemHandler);

    private void syncChange() {
        setChanged();
        if (level != null && !level.isClientSide()) {
            level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), 3);
        }
    }

    public AlchemicalCauldronBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.ALCHEMICAL_CAULDRON.get(), pos, state);
        this.manaStorage = new BlockManaCapability.BlockMana(MAX_MANA, RECEIVE_RATE, 0, true, false);
        this.manaHandler = LazyOptional.of(() -> manaStorage);
    }

    public static void serverTick(Level level, BlockPos pos, BlockState state, AlchemicalCauldronBlockEntity entity) {
        if (level.isClientSide()) return;

        boolean wasActive = state.getValue(AlchemicalCauldronBlock.ACTIVE);
        boolean shouldBeActive = entity.processing;

        // レシピチェック
        if (!entity.processing && entity.waterLevel > 0 && !entity.ingredients.isEmpty()) {
            entity.findAndStartRecipe();
        }

        // 処理中
        if (entity.processing && entity.currentRecipe != null) {
            // マナ消費チェック
            float manaPerTick = entity.currentRecipe.getManaCost() / (float) entity.processTime;
            if (entity.manaStorage.getMana() >= manaPerTick && entity.waterLevel > 0) {
                entity.manaStorage.setMana(entity.manaStorage.getMana() - manaPerTick);
                entity.waterLevel -= 0.001f; // 水を少しずつ消費
                entity.processProgress++;

                // パーティクル
                if (entity.processProgress % 5 == 0 && level instanceof ServerLevel serverLevel) {
                    double x = pos.getX() + 0.5;
                    double y = pos.getY() + 0.8;
                    double z = pos.getZ() + 0.5;
                    serverLevel.sendParticles(ModParticles.MANA_ABSORB.get(), x, y, z, 3, 0.3, 0.2, 0.3, 0.02);
                    serverLevel.sendParticles(ParticleTypes.WITCH, x, y, z, 1, 0.1, 0.1, 0.1, 0.01);
                }
                
                // サウンド（泡立ち音）
                if (entity.processProgress % 20 == 0) {
                    level.playSound(null, pos, ModSounds.CAULDRON_BUBBLE.get(), SoundSource.BLOCKS, 0.5f, 0.8f + level.random.nextFloat() * 0.4f);
                }

                // 完了チェック
                if (entity.processProgress >= entity.processTime) {
                    entity.completeAlchemy(pos);
                }
            } else {
                // マナ不足で一時停止
                entity.processing = false;
            }
        }

        // ブロック状態更新
        if (wasActive != shouldBeActive) {
            level.setBlock(pos, state.setValue(AlchemicalCauldronBlock.ACTIVE, shouldBeActive), 3);
        }

        entity.setChanged();
    }

    private void findAndStartRecipe() {
        if (level == null) return;

        Optional<AlchemyRecipe> recipe = level.getRecipeManager()
            .getAllRecipesFor(ModRecipes.ALCHEMY_TYPE.get())
            .stream()
            .filter(r -> r.matches(ingredients))
            .findFirst();

        if (recipe.isPresent()) {
            currentRecipe = recipe.get();
            processTime = currentRecipe.getProcessTime();
            processProgress = 0;
            processing = true;
        }
    }

    private void completeAlchemy(BlockPos pos) {
        if (level == null || currentRecipe == null) return;

        // 材料消費
        ingredients.clear();
        
        // 結果アイテムをスポーン
        ItemStack result = currentRecipe.getResultItem();
        double x = pos.getX() + 0.5;
        double y = pos.getY() + 1.0;
        double z = pos.getZ() + 0.5;
        
        if (outputBuffer.size() < MAX_OUTPUT) {
            outputBuffer.add(result.copy());
        } else {
            ItemEntity itemEntity = new ItemEntity(level, x, y, z, result);
            itemEntity.setDeltaMovement(0, 0.2, 0);
            level.addFreshEntity(itemEntity);
        }

        // エフェクト
        if (level instanceof ServerLevel serverLevel) {
            serverLevel.playSound(null, pos, ModSounds.RITUAL_COMPLETE.get(), SoundSource.BLOCKS, 1.0f, 1.2f);
            serverLevel.playSound(null, pos, ModSounds.STELLAR_MAGIC.get(), SoundSource.BLOCKS, 0.8f, 1.0f);
            serverLevel.sendParticles(ModParticles.STARDUST_SPARKLE.get(), x, y, z, 15, 0.3, 0.3, 0.3, 0.05);
            serverLevel.sendParticles(ModParticles.STAR_BURST.get(), x, y, z, 10, 0.2, 0.2, 0.2, 0.08);
            serverLevel.sendParticles(ParticleTypes.END_ROD, x, y, z, 10, 0.3, 0.3, 0.3, 0.03);
        }

        // リセット
        currentRecipe = null;
        processProgress = 0;
        processTime = 0;
        processing = false;
        
        level.sendBlockUpdated(pos, getBlockState(), getBlockState(), 3);
    }

    public boolean addItem(ItemStack stack) {
        // 月水バケツの処理
        if (stack.is(ModItems.MOONWATER_BUCKET.get())) {
            if (waterLevel < 1.0f) {
                waterLevel = 1.0f;
                setChanged();
                if (level != null) {
                    level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), 3);
                }
                return true;
            }
            return false;
        }

        // 通常のアイテム追加
        if (ingredients.size() < MAX_INGREDIENTS && !processing) {
            ingredients.add(stack.copyWithCount(1));
            setChanged();
            if (level != null) {
                level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), 3);
            }
            return true;
        }
        return false;
    }

    public ItemStack removeItem() {
        if (!ingredients.isEmpty() && !processing) {
            ItemStack removed = ingredients.remove(ingredients.size() - 1);
            setChanged();
            if (level != null) {
                level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), 3);
            }
            return removed;
        }
        return ItemStack.EMPTY;
    }

    public void dropContents() {
        if (level != null && !level.isClientSide()) {
            for (ItemStack stack : ingredients) {
                ItemEntity itemEntity = new ItemEntity(level,
                    worldPosition.getX() + 0.5,
                    worldPosition.getY() + 0.5,
                    worldPosition.getZ() + 0.5,
                    stack);
                level.addFreshEntity(itemEntity);
            }
            ingredients.clear();
        }
    }

    public float getMana() { return manaStorage.getMana(); }
    public float getMaxMana() { return manaStorage.getMaxMana(); }
    public float getWaterLevel() { return waterLevel; }
    public List<ItemStack> getIngredients() { return new ArrayList<>(ingredients); }
    public boolean isProcessing() { return processing; }
    public int getProcessProgress() { return processProgress; }
    public int getProcessTime() { return processTime; }

    @Override
    protected void saveAdditional(CompoundTag tag) {
        super.saveAdditional(tag);
        tag.put("manaStorage", manaStorage.serializeNBT());
        tag.putFloat("waterLevel", waterLevel);
        tag.putInt("processProgress", processProgress);
        tag.putInt("processTime", processTime);
        tag.putBoolean("processing", processing);

        ListTag ingredientList = new ListTag();
        for (ItemStack stack : ingredients) {
            CompoundTag itemTag = new CompoundTag();
            stack.save(itemTag);
            ingredientList.add(itemTag);
        }
        tag.put("ingredients", ingredientList);

        ListTag outputList = new ListTag();
        for (ItemStack stack : outputBuffer) {
            CompoundTag itemTag = new CompoundTag();
            stack.save(itemTag);
            outputList.add(itemTag);
        }
        tag.put("outputBuffer", outputList);
    }

    @Override
    public void load(CompoundTag tag) {
        super.load(tag);
        if (tag.contains("manaStorage")) {
            manaStorage.deserializeNBT(tag.getCompound("manaStorage"));
        }
        waterLevel = tag.getFloat("waterLevel");
        processProgress = tag.getInt("processProgress");
        processTime = tag.getInt("processTime");
        processing = tag.getBoolean("processing");

        ingredients.clear();
        ListTag ingredientList = tag.getList("ingredients", 10);
        for (int i = 0; i < ingredientList.size(); i++) {
            ingredients.add(ItemStack.of(ingredientList.getCompound(i)));
        }

        outputBuffer.clear();
        ListTag outputList = tag.getList("outputBuffer", 10);
        for (int i = 0; i < outputList.size(); i++) {
            outputBuffer.add(ItemStack.of(outputList.getCompound(i)));
        }
    }

    @Override
    public CompoundTag getUpdateTag() {
        CompoundTag tag = super.getUpdateTag();
        saveAdditional(tag);
        return tag;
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
            return manaHandler.cast();
        }
        if (cap == ForgeCapabilities.ITEM_HANDLER) {
            return itemHandlerOpt.cast();
        }
        if (cap == ForgeCapabilities.FLUID_HANDLER) {
            return fluidHandlerOpt.cast();
        }
        return super.getCapability(cap, side);
    }

    @Override
    public void invalidateCaps() {
        super.invalidateCaps();
        manaHandler.invalidate();
        itemHandlerOpt.invalidate();
        fluidHandlerOpt.invalidate();
    }
}
