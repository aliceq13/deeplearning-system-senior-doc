import { ButtonHTMLAttributes } from "react";

type Variant = "primary" | "secondary" | "ghost";
type Size = "md" | "lg";

interface Props extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: Size;
}

const base =
  "inline-flex items-center justify-center gap-2 rounded-xl font-bold " +
  "transition-colors focus-visible:outline-none disabled:opacity-50 disabled:cursor-not-allowed";

const variants: Record<Variant, string> = {
  primary: "bg-brand text-white hover:bg-brand-hover",
  secondary: "bg-surface text-brand border-2 border-brand hover:bg-surfaceAlt",
  ghost: "bg-transparent text-ink hover:bg-surfaceAlt",
};

const sizes: Record<Size, string> = {
  md: "min-h-touch px-5 text-lg",
  lg: "min-h-btn px-7 text-xl", // 시니어 기본: 큰 버튼(56px, 글자 ≥20px)
};

export function Button({ variant = "primary", size = "lg", className = "", ...rest }: Props) {
  return <button className={`${base} ${variants[variant]} ${sizes[size]} ${className}`} {...rest} />;
}
