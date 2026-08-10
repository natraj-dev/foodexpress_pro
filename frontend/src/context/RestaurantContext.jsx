import { createContext, useContext, useEffect, useState, useCallback } from "react";
import { restaurantApi } from "../api/endpoints";
import { useAuth } from "./AuthContext";

const RestaurantContext = createContext(null);

export function RestaurantProvider({ children }) {
  const { user } = useAuth();
  const [restaurants, setRestaurants] = useState([]);
  const [activeId, setActiveId] = useState(() => {
    const saved = localStorage.getItem("fx_active_restaurant_id");
    return saved ? Number(saved) : null;
  });
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(async () => {
    if (user?.role !== "RESTAURANT_OWNER") {
      setLoading(false);
      return;
    }
    setLoading(true);
    try {
      const { data } = await restaurantApi.myRestaurants();
      setRestaurants(data);
      if (data.length && !data.find((r) => r.id === activeId)) {
        setActiveId(data[0].id);
        localStorage.setItem("fx_active_restaurant_id", String(data[0].id));
      }
    } finally {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  function selectRestaurant(id) {
    setActiveId(id);
    localStorage.setItem("fx_active_restaurant_id", String(id));
  }

  const activeRestaurant = restaurants.find((r) => r.id === activeId) || null;

  return (
    <RestaurantContext.Provider value={{ restaurants, activeId, activeRestaurant, loading, refresh, selectRestaurant }}>
      {children}
    </RestaurantContext.Provider>
  );
}

export function useRestaurant() {
  const ctx = useContext(RestaurantContext);
  if (!ctx) throw new Error("useRestaurant must be used within RestaurantProvider");
  return ctx;
}
