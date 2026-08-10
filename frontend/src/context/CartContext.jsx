import { createContext, useContext, useState, useCallback, useEffect } from "react";
import { cartApi } from "../api/endpoints";
import { useAuth } from "./AuthContext";

const CartContext = createContext(null);

const EMPTY_CART = {
  restaurant_id: null,
  restaurant_name: null,
  items: [],
  coupon_code: null,
  subtotal: 0,
  discount_amount: 0,
  estimated_tax: 0,
  estimated_delivery_fee: 0,
  estimated_total: 0,
};

export function CartProvider({ children }) {
  const { user } = useAuth();
  const [cart, setCart] = useState(EMPTY_CART);
  const [loading, setLoading] = useState(false);

  const refreshCart = useCallback(async () => {
    if (!user || user.role !== "CUSTOMER") {
      setCart(EMPTY_CART);
      return;
    }
    setLoading(true);
    try {
      const { data } = await cartApi.get();
      setCart(data);
    } catch {
      // silently ignore - cart will retry on next mutating action
    } finally {
      setLoading(false);
    }
  }, [user]);

  useEffect(() => {
    refreshCart();
  }, [refreshCart]);

  const addItem = useCallback(
    async (payload, replaceExisting = false) => {
      const { data } = await cartApi.addItem(payload, replaceExisting);
      setCart(data);
      return data;
    },
    []
  );

  const updateItemQuantity = useCallback(async (itemId, quantity) => {
    const { data } = await cartApi.updateItem(itemId, { quantity });
    setCart(data);
  }, []);

  const removeItem = useCallback(async (itemId) => {
    const { data } = await cartApi.removeItem(itemId);
    setCart(data);
  }, []);

  const clearCart = useCallback(async () => {
    const { data } = await cartApi.clear();
    setCart(data);
  }, []);

  const applyCoupon = useCallback(async (code) => {
    const { data } = await cartApi.applyCoupon(code);
    setCart(data);
  }, []);

  const removeCoupon = useCallback(async () => {
    const { data } = await cartApi.removeCoupon();
    setCart(data);
  }, []);

  const itemCount = cart.items.reduce((sum, i) => sum + i.quantity, 0);

  return (
    <CartContext.Provider
      value={{ cart, loading, itemCount, refreshCart, addItem, updateItemQuantity, removeItem, clearCart, applyCoupon, removeCoupon }}
    >
      {children}
    </CartContext.Provider>
  );
}

export function useCart() {
  const ctx = useContext(CartContext);
  if (!ctx) throw new Error("useCart must be used within CartProvider");
  return ctx;
}
