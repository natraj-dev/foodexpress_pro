import { Link } from "react-router-dom";

export default function AuthLayout({ title, subtitle, children }) {
  return (
    <div className="min-h-screen grid lg:grid-cols-2 bg-flour">
      <div className="hidden lg:flex flex-col justify-between bg-ink bg-grain text-flour p-12 relative overflow-hidden">
        <Link to="/" className="flex items-center gap-2">
          <span className="w-9 h-9 rounded-lg bg-ember flex items-center justify-center font-display font-black text-white">F</span>
          <span className="font-display text-xl">FoodExpress <span className="text-ember">Pro</span></span>
        </Link>

        <div className="max-w-md">
          <p className="font-display text-4xl leading-tight mb-4">
            From <span className="italic text-ember">kitchen</span> to your door,
            <br /> tracked every step.
          </p>
          <p className="text-flour/60 text-sm">
            One platform for ordering, restaurant operations, delivery, and everything in between.
          </p>
        </div>

        <div className="ticket notch-ink p-5 max-w-xs">
          <div className="flex items-center justify-between font-mono text-xs text-ink/60">
            <span>#FX260804-00231</span>
            <span className="text-basil font-bold">DELIVERED</span>
          </div>
          <div className="ticket-stub-line my-3" />
          <p className="font-display text-ink text-lg">Butter Chicken Combo</p>
          <p className="text-xs text-ink/50 mt-1">2 items · Arrived in 28 min</p>
        </div>
      </div>

      <div className="flex items-center justify-center p-6 md:p-12">
        <div className="w-full max-w-sm">
          <div className="lg:hidden flex items-center gap-2 mb-8 justify-center">
            <span className="w-8 h-8 rounded-lg bg-ember flex items-center justify-center font-display font-black text-white">F</span>
            <span className="font-display text-lg text-ink">FoodExpress <span className="text-ember">Pro</span></span>
          </div>
          <h1 className="font-display text-2xl md:text-3xl text-ink mb-1.5">{title}</h1>
          {subtitle && <p className="text-sm text-slate-muted mb-6">{subtitle}</p>}
          {children}
        </div>
      </div>
    </div>
  );
}
