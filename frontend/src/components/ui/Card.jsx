export default function Card({ children, className = "", padded = true, hover = false, as: Comp = "div", ...rest }) {
  return (
    <Comp
      className={`bg-white rounded-xl2 border border-paper-dim shadow-card ${padded ? "p-5" : ""} ${
        hover ? "card-lift hover:shadow-lift" : ""
      } ${className}`}
      {...rest}
    >
      {children}
    </Comp>
  );
}
