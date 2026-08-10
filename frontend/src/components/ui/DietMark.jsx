export default function DietMark({ type }) {
  const isVeg = type === "VEG" || type === "VEGAN";
  return (
    <span
      className={`diet-mark ${isVeg ? "veg" : "nonveg"}`}
      title={isVeg ? "Vegetarian" : "Non-Vegetarian"}
      aria-label={isVeg ? "Vegetarian" : "Non-Vegetarian"}
    >
      <span />
    </span>
  );
}
