import React from "react";

export interface BrandIconProps extends React.SVGProps<SVGSVGElement> {
  size?: number | string;
  variant?: "solid" | "outline" | "duo";
  accentColor?: string;
}

/**
 * 1. Official WISHES House + Star Monogram
 * Derived directly from 30%.pptx Slide 18 (Logo Construction Grid, 3x × 3x module).
 */
export function WishesHouseStarIcon({
  size = 24,
  className = "",
  accentColor = "#FAF076",
  variant = "solid",
  ...props
}: BrandIconProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 88 88"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
      {...props}
    >
      {/* House cozy kitchen walls */}
      <path
        d="M30 40V77H72V36"
        stroke="currentColor"
        strokeWidth="4.2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      {/* Arched doorway */}
      <path
        d="M42 77C42.8 65.5 46.5 59 50 59C53.5 59 57.2 65.5 58 77"
        stroke="currentColor"
        strokeWidth="3.8"
        strokeLinecap="round"
      />
      {/* Warm doorknob */}
      <circle cx="53.2" cy="69.5" r="2.2" fill={variant === "duo" ? accentColor : "currentColor"} />
      {/* Dynamic asymmetric Star Roof reaching outward */}
      <path
        d="M6 74.5L27.5 41.2L24.8 5.5L56.8 27.4L81.2 23.8L70 41.5L6 74.5Z"
        fill={variant === "outline" ? "none" : "currentColor"}
        stroke="currentColor"
        strokeWidth={variant === "outline" ? "3.8" : "1.5"}
        strokeLinejoin="round"
      />
    </svg>
  );
}

/**
 * 2. Official WISHES Soft-Edged 5-Point Wonky Star
 * Matches Slide 17 ("Soft-edged star points reaching outward") & Slide 28 Brand Pattern.
 * Zero generic sharp polygon or emoji aesthetics.
 */
export function WishesStarIcon({
  size = 18,
  className = "",
  variant = "solid",
  accentColor = "#ED3995",
  ...props
}: BrandIconProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
      {...props}
    >
      <path
        d="M15.1 3.2C15.5 2.1 17.1 2.1 17.6 3.2L20.3 9.3C20.5 9.8 21.0 10.1 21.5 10.2L28.1 11.0C29.3 11.2 29.8 12.7 28.9 13.5L24.0 18.0C23.6 18.4 23.4 18.9 23.5 19.4L24.8 26.0C25.0 27.2 23.8 28.1 22.7 27.5L16.9 24.2C16.4 23.9 15.9 23.9 15.4 24.2L9.5 27.4C8.4 28.0 7.2 27.1 7.4 25.9L8.7 19.3C8.8 18.8 8.6 18.3 8.2 17.9L3.4 13.3C2.5 12.5 3.0 11.0 4.2 10.8L10.8 10.1C11.3 10.0 11.8 9.7 12.0 9.2L15.1 3.2Z"
        fill={variant === "outline" ? "none" : "currentColor"}
        stroke={variant === "duo" ? accentColor : "currentColor"}
        strokeWidth={variant === "outline" ? "2.4" : variant === "duo" ? "1.6" : "0"}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      {variant === "duo" && (
        <circle cx="13.2" cy="13.5" r="1.5" fill="#FFFFFF" fillOpacity="0.75" />
      )}
    </svg>
  );
}

/**
 * 3. Coquette Satin Ribbon Bow (Slide 59 & Cake Topper Signature)
 */
export function WishesRibbonBowIcon({
  size = 20,
  className = "",
  variant = "solid",
  ...props
}: BrandIconProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
      {...props}
    >
      <path
        d="M16 14.5C12.5 9.2 5.2 7.5 4.2 12.5C3.3 17.1 9.8 18.8 14.8 16.5M16 14.5C19.5 9.2 26.8 7.5 27.8 12.5C28.7 17.1 22.2 18.8 17.2 16.5M14.8 16.8L9.5 26.5L13.2 25.4L15.6 18.5M17.2 16.8L22.5 26.5L18.8 25.4L16.4 18.5"
        fill={variant === "solid" ? "currentColor" : "none"}
        fillOpacity={variant === "solid" ? "0.18" : "0"}
        stroke="currentColor"
        strokeWidth="2.2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <rect
        x="13.6"
        y="12.6"
        width="4.8"
        height="4.8"
        rx="2.2"
        fill="currentColor"
      />
    </svg>
  );
}

/**
 * 4. Twin Glossy Ruby Cherries (Hero Cake Crown Ornament)
 */
export function WishesCherryIcon({
  size = 20,
  className = "",
  ...props
}: BrandIconProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
      {...props}
    >
      <path
        d="M10.5 18.5C11.2 12.2 15.5 7.5 21.5 5.2M21.5 5.2C19.8 11.2 20.6 15.2 22.2 19.2M21.5 5.2C24.2 4.8 26.5 6.2 27.2 8.2"
        stroke="currentColor"
        strokeWidth="2.1"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <circle cx="9.8" cy="22.2" r="5.2" fill="currentColor" />
      <circle cx="22.2" cy="23.2" r="4.8" fill="currentColor" />
      <path d="M7.6 20.5C8.0 19.5 9.0 19.0 10.0 19.2" stroke="#FFFFFF" strokeWidth="1.4" strokeLinecap="round" />
      <path d="M20.2 21.5C20.6 20.6 21.5 20.2 22.4 20.4" stroke="#FFFFFF" strokeWidth="1.4" strokeLinecap="round" />
    </svg>
  );
}

/**
 * 5. Twisted Pastel Birthday Candle (Make A Wish Ritual)
 */
export function WishesCandleIcon({
  size = 20,
  className = "",
  accentColor = "#FAF076",
  ...props
}: BrandIconProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
      {...props}
    >
      {/* Warm Flame */}
      <path
        d="M16 3.2C16 3.2 19.8 7.2 19.8 9.8C19.8 11.9 18.1 13.5 16 13.5C13.9 13.5 12.2 11.9 12.2 9.8C12.2 7.2 16 3.2 16 3.2Z"
        fill={accentColor}
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinejoin="round"
      />
      {/* Candle Body with diagonal spiral stripes */}
      <rect x="12.5" y="15" width="7" height="13.5" rx="2.5" stroke="currentColor" strokeWidth="2.1" />
      <path d="M12.8 19.5L19.2 17.2M12.8 24.2L19.2 21.9" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
    </svg>
  );
}

/**
 * 6. Playful Toyhouse Packaging Box (Matches Slide 30 & 31)
 */
export function WishesHouseBoxIcon({
  size = 20,
  className = "",
  ...props
}: BrandIconProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
      {...props}
    >
      <path
        d="M5 14.5L16 5.5L27 14.5"
        stroke="currentColor"
        strokeWidth="2.2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        d="M7.5 13V26.5H24.5V13"
        stroke="currentColor"
        strokeWidth="2.2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        d="M13.5 26.5V20.5C13.5 19.1 14.6 18 16 18C17.4 18 18.5 19.1 18.5 20.5V26.5"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
      />
      <circle cx="16" cy="12.5" r="1.6" fill="currentColor" />
    </svg>
  );
}

/**
 * 7. Mascot Sculpted Dessert Fork / Spoon (Slide 38 Gift Set)
 */
export function WishesForkIcon({
  size = 20,
  className = "",
  ...props
}: BrandIconProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
      {...props}
    >
      <path
        d="M11 5V12.5C11 15.2 13.2 17.2 16 17.2C18.8 17.2 21 15.2 21 12.5V5M16 5V17.2M16 17.2V27.5"
        stroke="currentColor"
        strokeWidth="2.2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <circle cx="16" cy="27.2" r="2.2" fill="currentColor" />
    </svg>
  );
}

/**
 * 8. Celebration Cake Tier Icon (Custom Bezier Vector)
 */
export function WishesCakeIcon({
  size = 18,
  className = "",
  ...props
}: BrandIconProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
      {...props}
    >
      <path d="M16 4.5V8.5" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" />
      <circle cx="16" cy="4" r="1.6" fill="currentColor" />
      <rect x="8.5" y="9" width="15" height="7" rx="2.5" stroke="currentColor" strokeWidth="2.1" />
      <rect x="5" y="16" width="22" height="10.5" rx="3" stroke="currentColor" strokeWidth="2.1" />
      <path
        d="M5.5 20.5C7.5 22.2 9.5 22.2 11.5 20.5C13.5 22.2 15.5 22.2 17.5 20.5C19.5 22.2 21.5 22.2 23.5 20.5C24.8 21.6 25.8 21.8 26.8 21"
        stroke="currentColor"
        strokeWidth="1.9"
        strokeLinecap="round"
      />
    </svg>
  );
}

/**
 * 9. Artisanal Laminated Croissant Icon (Custom Bezier Vector)
 */
export function WishesCroissantIcon({
  size = 18,
  className = "",
  ...props
}: BrandIconProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
      {...props}
    >
      <path
        d="M6.2 21.5C4.2 17.5 6.8 11.2 12.2 9.5C14.8 8.7 17.2 8.7 19.8 9.5C25.2 11.2 27.8 17.5 25.8 21.5C24.6 23.8 21.8 23.5 20.8 21.2C19.4 18.8 12.6 18.8 11.2 21.2C10.2 23.5 7.4 23.8 6.2 21.5Z"
        stroke="currentColor"
        strokeWidth="2.1"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path d="M12.2 9.8L13.5 18.8M19.8 9.8L18.5 18.8" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" />
    </svg>
  );
}
