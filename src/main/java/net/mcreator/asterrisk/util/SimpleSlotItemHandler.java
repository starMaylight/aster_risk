package net.mcreator.asterrisk.util;

import net.minecraft.world.item.ItemStack;
import net.minecraftforge.items.IItemHandler;

import javax.annotation.Nonnull;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;
import java.util.function.Predicate;
import java.util.function.Supplier;

/**
 * 単一スロットのBlockEntity（流星召喚陣・月相の金床・天体エンチャント台など）を
 * ホッパー／パイプから扱えるようにする汎用IItemHandler。
 *
 * 内部のItemStackフィールドをgetter/setterで橋渡しするだけなので、
 * 既存の右クリック操作と状態を共有できる。
 */
public class SimpleSlotItemHandler implements IItemHandler {

    private final Supplier<ItemStack> getter;
    private final Consumer<ItemStack> setter;
    private final Predicate<ItemStack> validator;
    /** trueを返す間は搬入・搬出を拒否する（処理中のロック用） */
    private final BooleanSupplier locked;
    private final Runnable onChanged;

    public SimpleSlotItemHandler(Supplier<ItemStack> getter, Consumer<ItemStack> setter,
                                 Predicate<ItemStack> validator, BooleanSupplier locked,
                                 Runnable onChanged) {
        this.getter = getter;
        this.setter = setter;
        this.validator = validator;
        this.locked = locked;
        this.onChanged = onChanged;
    }

    @Override
    public int getSlots() {
        return 1;
    }

    @Nonnull
    @Override
    public ItemStack getStackInSlot(int slot) {
        return slot == 0 ? getter.get() : ItemStack.EMPTY;
    }

    @Nonnull
    @Override
    public ItemStack insertItem(int slot, @Nonnull ItemStack stack, boolean simulate) {
        if (slot != 0 || stack.isEmpty()) return stack;
        if (locked.getAsBoolean()) return stack;
        if (!getter.get().isEmpty()) return stack;
        if (!validator.test(stack)) return stack;

        if (!simulate) {
            setter.accept(stack.copyWithCount(1));
            onChanged.run();
        }
        ItemStack rest = stack.copy();
        rest.shrink(1);
        return rest;
    }

    @Nonnull
    @Override
    public ItemStack extractItem(int slot, int amount, boolean simulate) {
        if (slot != 0 || amount <= 0) return ItemStack.EMPTY;
        if (locked.getAsBoolean()) return ItemStack.EMPTY;

        ItemStack current = getter.get();
        if (current.isEmpty()) return ItemStack.EMPTY;

        ItemStack result = current.copy();
        if (!simulate) {
            setter.accept(ItemStack.EMPTY);
            onChanged.run();
        }
        return result;
    }

    @Override
    public int getSlotLimit(int slot) {
        return 1;
    }

    @Override
    public boolean isItemValid(int slot, @Nonnull ItemStack stack) {
        return slot == 0 && !locked.getAsBoolean() && validator.test(stack);
    }
}
