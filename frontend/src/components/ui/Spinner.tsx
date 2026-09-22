import React from "react";

interface SpinnerProps {
  size?: "sm" | "md" | "lg";
  className?: string;
}

const sizeMap = { sm: "w-4 h-4", md: "w-7 h-7", lg: "w-10 h-10" };

const Spinner: React.FC<SpinnerProps> = ({ size = "md", className = "" }) => (
  <div
    className={`${sizeMap[size]} ${className} animate-spin rounded-full border-2 border-white/20 border-t-brand-400`}
    role="status"
    aria-label="Loading"
  />
);

export default Spinner;
