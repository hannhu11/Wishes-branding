import React from "react";

export interface BrandIconProps extends React.SVGProps<SVGSVGElement> {
  size?: number | string;
  variant?: "solid" | "outline" | "duo";
  accentColor?: string;
}

/**
 * 1. Official WISH Wonky 5-Point Star
 */
export function WishesStarIcon({
  size = 18,
  className = "",
  variant = "solid",
  accentColor = "#FF2E9B",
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
    </svg>
  );
}

/**
 * 2. Asymmetric Roof House Arch
 */
export function WishesHouseArchIcon({
  size = 22,
  className = "",
  variant = "solid",
  ...props
}: BrandIconProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 36 36"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
      {...props}
    >
      <path
        d="M5 16L14.5 5.2C15.1 4.5 16.1 4.4 16.9 4.9L31.4 13.4C32.2 13.9 32.1 15.1 31.2 15.4L29 16.1V29.5C29 30.6 28.1 31.5 27 31.5H9C7.9 31.5 7 30.6 7 29.5V16.8L5.5 17.2C4.7 17.4 4.4 16.6 5 16Z"
        fill={variant === "outline" ? "none" : "currentColor"}
        stroke="currentColor"
        strokeWidth={variant === "outline" ? "2.2" : "0"}
        strokeLinejoin="round"
      />
      <path
        d="M14.5 31.5V22.5C14.5 20.6 16.1 19 18 19C19.9 19 21.5 20.6 21.5 22.5V31.5"
        fill={variant === "outline" ? "none" : "#FFFFFF"}
        stroke={variant === "outline" ? "currentColor" : "none"}
        strokeWidth="2"
      />
    </svg>
  );
}

/**
 * 3. Scalloped Lace Heart
 */
export function WishesLaceHeartIcon({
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
        d="M16 27.2C15.5 27.2 5 20.4 5 12.2C5 8.5 7.9 5.8 11.2 5.8C13.3 5.8 15.1 6.9 16 8.5C16.9 6.9 18.7 5.8 20.8 5.8C24.1 5.8 27 8.5 27 12.2C27 20.4 16.5 27.2 16 27.2Z"
        fill="currentColor"
        stroke="currentColor"
        strokeWidth="2.2"
        strokeDasharray="1.5 2.4"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

/**
 * 4. WISH Star-Handle Spoon
 */
export function WishesStarSpoonIcon({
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
        d="M16 14.5C13.2 14.5 11 17.2 11 21C11 24.8 13.2 28 16 28C18.8 28 21 24.8 21 21C21 17.2 18.8 14.5 16 14.5Z"
        stroke="currentColor"
        strokeWidth="2.1"
      />
      <path d="M16 14.5V10" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" />
      <path
        d="M16 3.5L17.4 6.3L20.5 6.8L18.2 9L18.8 12.1L16 10.6L13.2 12.1L13.8 9L11.5 6.8L14.6 6.3L16 3.5Z"
        fill="currentColor"
        stroke="currentColor"
        strokeWidth="1.2"
        strokeLinejoin="round"
      />
    </svg>
  );
}

/**
 * 5. Satin Ribbon Bow (Sticker & Cake Ornament)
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
        fillOpacity={variant === "solid" ? "0.2" : "0"}
        stroke="currentColor"
        strokeWidth="2.2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <rect x="13.6" y="12.6" width="4.8" height="4.8" rx="2.2" fill="currentColor" />
    </svg>
  );
}

/**
 * 6. Celebration Candle (Sticker & Wish Ritual)
 */
export function WishesCandleIcon({
  size = 20,
  className = "",
  accentColor = "#FFF96D",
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
        d="M16 3.2C16 3.2 19.8 7.2 19.8 9.8C19.8 11.9 18.1 13.5 16 13.5C13.9 13.5 12.2 11.9 12.2 9.8C12.2 7.2 16 3.2 16 3.2Z"
        fill={accentColor}
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinejoin="round"
      />
      <rect x="12.5" y="15" width="7" height="13.5" rx="2.5" stroke="currentColor" strokeWidth="2.1" />
      <path d="M12.8 19.5L19.2 17.2M12.8 24.2L19.2 21.9" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
    </svg>
  );
}

/**
 * 7. Ruby Cherry Crown (Sticker & Cake Ornament)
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
 * 8. Celebration Cake Icon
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
 * 9. Wishes Packaging Box Icon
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
 * 10. Clean Editorial Instagram SVG Icon (Zero generic social trash icons)
 */
export function WishesInstagramIcon({
  size = 18,
  className = "",
  ...props
}: BrandIconProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
      {...props}
    >
      <rect x="3" y="3" width="18" height="18" rx="5.5" stroke="currentColor" strokeWidth="1.9" />
      <circle cx="12" cy="12" r="4.2" stroke="currentColor" strokeWidth="1.9" />
      <circle cx="17.2" cy="6.8" r="1.2" fill="currentColor" />
    </svg>
  );
}

/**
 * 11. Mini Daisy Blossom (Piping Pattern Chip)
 */
export function WishesFlowerIcon({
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
      <circle cx="16" cy="7.5" r="4.2" fill="currentColor" fillOpacity="0.22" stroke="currentColor" strokeWidth="2" />
      <circle cx="24" cy="13.5" r="4.2" fill="currentColor" fillOpacity="0.22" stroke="currentColor" strokeWidth="2" />
      <circle cx="21" cy="22.8" r="4.2" fill="currentColor" fillOpacity="0.22" stroke="currentColor" strokeWidth="2" />
      <circle cx="11" cy="22.8" r="4.2" fill="currentColor" fillOpacity="0.22" stroke="currentColor" strokeWidth="2" />
      <circle cx="8" cy="13.5" r="4.2" fill="currentColor" fillOpacity="0.22" stroke="currentColor" strokeWidth="2" />
      <circle cx="16" cy="15.8" r="3.4" fill="currentColor" />
    </svg>
  );
}

/**
 * 12. Classic Scalloped Piping Border (Piping Pattern Chip)
 */
export function WishesScallopIcon({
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
        d="M4 13C6.5 9.5 9.5 9.5 12 13C14.5 9.5 17.5 9.5 20 13C22.5 9.5 25.5 9.5 28 13"
        stroke="currentColor"
        strokeWidth="2.2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        d="M4 20.5C6.5 17 9.5 17 12 20.5C14.5 17 17.5 17 20 20.5C22.5 17 25.5 17 28 20.5"
        stroke="currentColor"
        strokeWidth="2.2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <circle cx="8" cy="15.2" r="1.3" fill="currentColor" />
      <circle cx="16" cy="15.2" r="1.3" fill="currentColor" />
      <circle cx="24" cy="15.2" r="1.3" fill="currentColor" />
    </svg>
  );
}
