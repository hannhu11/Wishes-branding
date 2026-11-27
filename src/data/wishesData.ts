export type ProductCategory = "cakes" | "baked-goods" | "combo";
export type MenuShelfId = "cakes-big" | "cakes-small" | "combo" | "baked-goods";

export interface ProductImage {
  src: string;
  alt: string;
  variantTag?: string;
}

export interface ProductOptionGroup {
  label: string;
  labelEn?: string;
  choices: {
    id: string;
    label: string;
    priceDelta?: number;
    overridePrice?: number;
    imageSrc?: string;
  }[];
}

export interface WishesProduct {
  id: string;
  lineNumber: string;
  displayName: string; // ASCII for display font
  viName: string;
  category: ProductCategory;
  shelfId?: MenuShelfId;
  cardTitle?: string;
  cardTitleEn?: string;
  sizeBadge?: string;
  statusTag?: "NEW IN" | "SIGNATURE";
  comboPairImages?: [string, string];
  badgeText: string;
  priceRangeLabel: string;
  basePrice: number;
  imageSrc: string;
  images: ProductImage[];
  shortDesc: string;
  fullDesc: string;
  fullDescEn?: string;
  highlights?: string[];
  notes?: string[];
  optionGroups: ProductOptionGroup[];
}

export interface MenuShelfSectionMeta {
  id: MenuShelfId;
  titleVi: string;
  titleEn: string;
  subtitleVi: string;
  subtitleEn: string;
}

export const BRAND_CONTACT = {
  brandName: "WISH",
  slogan: "Make a Wish. Take a Bite.",
  website: "wishesvn.store",
  email: "wishbake@gmail.com",
  instagram: "@wish.bake",
  instagramUrl: "https://www.instagram.com/wish.bake/",
  address: "Phan Huy Ích, Gò Vấp, TP. Hồ Chí Minh",
  addressFullVi: "Phan Huy Ích, Gò Vấp, Hồ Chí Minh, Việt Nam",
  addressFullEn: "Phan Huy Ich, Go Vap, Ho Chi Minh City, Vietnam",
  hours: "8:00 am – 9:00 pm mỗi ngày",
  hoursShort: "8:00 am - 9:00 pm",
};

export const WISHES_PRODUCTS: WishesProduct[] = [
  {
    id: "croissant",
    lineNumber: "01",
    displayName: "Croissant",
    viName: "Bánh Sừng Bò Thủ Công",
    category: "baked-goods",
    badgeText: "55.000đ",
    priceRangeLabel: "55.000 – 65.000 VNĐ",
    basePrice: 55000,
    imageSrc: "/assets/products/croissant-pink.png",
    images: [
      {
        src: "/assets/products/croissant-pink.png",
        alt: "Croissant phủ sốt hồng và hạt trai ngọt ngào tại WISH",
        variantTag: "Sốt Hồng Signature",
      },
      {
        src: "/assets/products/croissant-plate.jpg",
        alt: "Croissant bơ Pháp nướng vàng giòn trên đĩa gốm",
        variantTag: "Bơ Pháp Nguyên Bản",
      },
      {
        src: "/assets/products/croissant-tray.jpg",
        alt: "Khay bánh Croissant ngàn lớp mới ra lò tại tiệm WISH",
        variantTag: "Mẻ Bánh Mới Lò",
      },
    ],
    shortDesc:
      "Bánh ngàn lớp lên men tự nhiên giòn rụm, thơm lừng bơ Pháp kèm tùy chọn nhân kem & sốt phủ.",
    fullDesc:
      "Croissant là loại bánh ngọt nhẹ nhàng hình lưỡi liềm, làm từ bột cán lớp lên men bằng men nở với bơ gấp lặp lại nhiều tầng. Kết cấu nhiều lớp xốp, giòn rụm đặc trưng kết hợp sốt phủ và nhân kem tùy chọn.",
    highlights: [
      "Bột cán lớp lên men tự nhiên, vỏ giòn rụm, ruột tơi xốp",
      "3 lựa chọn nhân kem: Không nhân / Vani / Sô-cô-la",
      "2 lựa chọn sốt phủ: Kem vani / Sô-cô-la",
    ],
    optionGroups: [
      {
        label: "Nhân kem (Cream fill-in)",
        choices: [
          { id: "none", label: "Không nhân", overridePrice: 55000 },
          { id: "vanilla", label: "Nhân Vani", overridePrice: 65000 },
          { id: "chocolate", label: "Nhân Sô-cô-la", overridePrice: 65000 },
        ],
      },
      {
        label: "Sốt phủ (Sauce)",
        choices: [
          { id: "sauce-vani", label: "Sốt Kem Vani" },
          { id: "sauce-choco", label: "Sốt Sô-cô-la" },
        ],
      },
    ],
  },
  {
    id: "cinnamon-roll",
    lineNumber: "02",
    displayName: "Cinnamon Roll",
    viName: "Bánh Cuộn Quế",
    category: "baked-goods",
    badgeText: "45.000đ",
    priceRangeLabel: "45.000 VNĐ",
    basePrice: 45000,
    imageSrc: "/assets/products/cinnamon-roll-stars.png",
    images: [
      {
        src: "/assets/products/cinnamon-roll-stars.png",
        alt: "Bánh cuộn quế phủ kem đường và cốm sao pastel tại WISH",
        variantTag: "Cốm Sao Pastel",
      },
      {
        src: "/assets/products/cinnamon-rolls-platter.jpg",
        alt: "Đĩa bánh cuộn quế phủ kem icing vani ấm nóng",
        variantTag: "Phủ Kem Ấm Nóng",
      },
      {
        src: "/assets/products/cinnamon-roll-closeup.jpg",
        alt: "Cận cảnh bánh cuộn quế mềm xốp bên khay nướng",
        variantTag: "Thơm Nồng Quế Bơ",
      },
    ],
    shortDesc:
      "Cuộn quế thơm nồng bơ đường, dùng ấm cùng lớp kem đường Vani hoặc Sô-cô-la.",
    fullDesc:
      "Bánh cuộn quế dạng tròn làm từ bột lên men nở, phết hỗn hợp quế, đường và bơ rồi cuộn tròn nướng vàng. Thưởng thức ngon nhất khi còn ấm cùng lớp kem đường (icing) Vani hoặc Sô-cô-la và cốm sao pastel.",
    highlights: [
      "Hương quế ấm áp quyện bơ đường thơm lừng",
      "Phủ lớp kem icing mịn màng tùy chọn Vani hoặc Sô-cô-la",
      "Đồng giá 45.000 VNĐ mỗi phần",
    ],
    optionGroups: [
      {
        label: "Lớp kem phủ (Cream)",
        choices: [
          { id: "vanilla", label: "Kem Vani (Vanilla)" },
          { id: "chocolate", label: "Kem Sô-cô-la (Chocolate)" },
        ],
      },
    ],
  },
  {
    id: "cookie",
    lineNumber: "03",
    displayName: "Cookie",
    viName: "Bánh Quy Gấu & Ngôi Sao",
    category: "baked-goods",
    badgeText: "20.000đ+",
    priceRangeLabel: "20.000 – 50.000 VNĐ",
    basePrice: 35000,
    imageSrc: "/assets/products/cookie-bear-blanket.png",
    images: [
      {
        src: "/assets/products/cookie-bear-blanket.png",
        alt: "Bánh quy Gấu Ngủ Đắp Chăn Xanh Hồng thủ công",
        variantTag: "Gấu Đắp Chăn",
      },
      {
        src: "/assets/products/cookie-assorted-flatlay.jpg",
        alt: "Bộ sưu tập bánh quy đủ vị hồng dâu, sô-cô-la và bơ sữa",
        variantTag: "Mix Đủ Vị",
      },
      {
        src: "/assets/products/cookie-seasalt-choco.jpg",
        alt: "Bánh quy sô-cô-la đen muối biển nướng vàng cạnh",
        variantTag: "Sô-cô-la Muối Biển",
      },
      {
        src: "/assets/products/cookie-star-swirl.png",
        alt: "Bánh quy Ngôi Sao Xoáy và Gấu Tím",
        variantTag: "Sao Vàng & Gấu Tím",
      },
      {
        src: "/assets/products/cookie-bear-twin.png",
        alt: "Bánh quy Đôi Gấu Xanh Vàng",
        variantTag: "Đôi Gấu Xanh Vàng",
      },
      {
        src: "/assets/products/cookie-bear-choco.png",
        alt: "Bánh quy Sô-cô-la Gấu Vàng",
        variantTag: "Sô-cô-la Gấu Vàng",
      },
      {
        src: "/assets/products/cookie-bear-pink.png",
        alt: "Bánh quy Gấu Hồng Bơ Giòn",
        variantTag: "Gấu Hồng Bơ Giòn",
      },
    ],
    shortDesc:
      "Đa dạng kết cấu từ giòn tan, giòn rụm đến mềm dẻo; dễ tùy chỉnh tạo hình gấu & sao.",
    fullDesc:
      "Bánh quy nướng nhỏ thủ công với nhiều kết cấu từ giòn tan, giòn rụm đến mềm dẻo tùy phương pháp nướng. Bộ sưu tập tạo hình Gấu đắp chăn xanh hồng, Gấu tím ngôi sao, Gấu sô-cô-la và cookie muối biển mang lại niềm vui vị giác lẫn thị giác.",
    highlights: [
      "Đa dạng hương vị & kết cấu (giòn tan, giòn rụm, mềm dẻo)",
      "Dễ tùy chỉnh tạo hình, tiện lợi làm quà tặng hoặc ăn nhẹ",
      "Đóng gói hộp kín giúp giữ trọn độ thơm ngon nhiều ngày",
    ],
    notes: [
      "Bảo quản & thưởng thức: Bánh quy ngon nhất khi giữ trong hộp kín ở nơi khô thoáng và nâng niu nhẹ tay để giữ trọn nét tạo hình gấu xinh xắn.",
    ],
    optionGroups: [
      {
        label: "Chọn mẫu tạo hình (Cookie Design)",
        choices: [
          {
            id: "bear-blanket",
            label: "Gấu Ngủ Đắp Chăn (45.000đ)",
            overridePrice: 45000,
            imageSrc: "/assets/products/cookie-bear-blanket.png",
          },
          {
            id: "seasalt-choco",
            label: "Sô-cô-la Muối Biển (35.000đ)",
            overridePrice: 35000,
            imageSrc: "/assets/products/cookie-seasalt-choco.jpg",
          },
          {
            id: "assorted-box",
            label: "Combo Cookie Đủ Vị (50.000đ)",
            overridePrice: 50000,
            imageSrc: "/assets/products/cookie-assorted-flatlay.jpg",
          },
          {
            id: "star-swirl",
            label: "Sao Vàng & Gấu Tím (40.000đ)",
            overridePrice: 40000,
            imageSrc: "/assets/products/cookie-star-swirl.png",
          },
          {
            id: "bear-twin",
            label: "Đôi Gấu Xanh Vàng (50.000đ)",
            overridePrice: 50000,
            imageSrc: "/assets/products/cookie-bear-twin.png",
          },
          {
            id: "bear-choco",
            label: "Sô-cô-la Gấu Vàng (35.000đ)",
            overridePrice: 35000,
            imageSrc: "/assets/products/cookie-bear-choco.png",
          },
          {
            id: "bear-pink",
            label: "Gấu Hồng Bơ Giòn (20.000đ)",
            overridePrice: 20000,
            imageSrc: "/assets/products/cookie-bear-pink.png",
          },
        ],
      },
      {
        label: "Kết cấu ưa thích (Texture)",
        choices: [
          { id: "crispy", label: "Giòn rụm" },
          { id: "crunchy", label: "Giòn tan" },
          { id: "chewy", label: "Mềm dẻo" },
        ],
      },
    ],
  },
  {
    id: "egg-tart",
    lineNumber: "04",
    displayName: "Egg Tart",
    viName: "Bánh Tart Trứng 8 Vị",
    category: "baked-goods",
    badgeText: "25.000đ",
    priceRangeLabel: "25.000 VNĐ",
    basePrice: 25000,
    imageSrc: "/assets/products/egg-tart-plate.jpg",
    images: [
      {
        src: "/assets/products/egg-tart-plate.jpg",
        alt: "3 chiếc bánh tart trứng nướng vàng giòn trên đĩa",
        variantTag: "Nướng Cháy Cạnh",
      },
      {
        src: "/assets/products/egg-tart-tray.jpg",
        alt: "Khay bánh tart trứng Pastel de Nata mới ra lò",
        variantTag: "Pastel de Nata",
      },
    ],
    shortDesc:
      "Vỏ tart ngàn lớp giòn xốp ôm trọn nhân kem trứng nướng cháy cạnh cùng 8 hương vị.",
    fullDesc:
      "Egg Tart gồm lớp vỏ bánh ngọt/bột ngàn lớp bên ngoài nướng vàng ươm, bên trong là nhân kem trứng mềm tan. Phục vụ đầy đủ 8 hương vị phổ biến được yêu thích nhất tại WISH.",
    highlights: [
      "Vỏ bột ngàn lớp giòn thơm, nhân kem trứng béo mịn",
      "8 hương vị phong phú đồng giá 25.000 VNĐ / chiếc",
    ],
    optionGroups: [
      {
        label: "Chọn hương vị (8 Flavors)",
        choices: [
          { id: "classic", label: "Classic Egg Custard (Truyền thống)" },
          { id: "portuguese", label: "Pastel de Nata (Bồ Đào Nha)" },
          { id: "coconut", label: "Coconut (Dừa)" },
          { id: "chocolate", label: "Chocolate (Sô-cô-la)" },
          { id: "matcha", label: "Matcha (Trà xanh)" },
          { id: "cheese", label: "Cheese (Phô mai)" },
          { id: "coffee", label: "Coffee (Cà phê)" },
          { id: "lemon", label: "Lemon (Chanh)" },
        ],
      },
    ],
  },
  {
    id: "big-cakes",
    lineNumber: "05A",
    displayName: "Big Cakes",
    viName: "Bánh Kem Nghệ Thuật (12cm & 16cm)",
    category: "cakes",
    badgeText: "220.000đ+",
    priceRangeLabel: "220.000 – 450.000 VNĐ",
    basePrice: 280000,
    imageSrc: "/assets/products/cake-cat-white.png",
    images: [
      {
        src: "/assets/products/cake-cat-white.png",
        alt: "Bánh kem Mèo Trắng Sao Hồng nghệ thuật",
        variantTag: "Mèo Trắng Sao Hồng",
      },
      {
        src: "/assets/products/cake-cat-black.png",
        alt: "Bánh kem Mèo Đen Tai Xoắn hồng nổi bật",
        variantTag: "Mèo Đen Tai Xoắn",
      },
      {
        src: "/assets/products/cake-cat-star-white.jpg",
        alt: "Bánh kem Mèo Sao Cherry trang trí kem tươi",
        variantTag: "Mèo Sao Cherry",
      },
      {
        src: "/assets/products/cake-cat-rainbow.jpg",
        alt: "Bánh kem Mèo Tie-Dye Nơ Hồng rực rỡ",
        variantTag: "Mèo Tie-Dye Nơ Hồng",
      },
      {
        src: "/assets/products/cake-cat-glasses.jpg",
        alt: "Bánh kem Mèo Kính Ngôi Sao cá tính",
        variantTag: "Mèo Kính Ngôi Sao",
      },
    ],
    shortDesc:
      "Bánh kem tạo hình độc bản 12cm & 16cm với 3 vị Signature (Cheesecake, Tiramisu, Red Velvet) hoặc Custom.",
    fullDesc:
      "Mỗi chiếc Big Cake kích thước 12cm hoặc 16cm tại WISH được tạo hình chú mèo nghệ thuật độc bản với sắc màu pop-pastel nổi bật, kết hợp cùng 3 dòng cốt vị Signature hoặc thiết kế Custom theo điều ước riêng của bạn.",
    highlights: [
      "2 kích thước tiêu chuẩn: 12cm (220.000–320.000đ) & 16cm (350.000–450.000đ)",
      "3 hương vị Signature: Cheesecake, Tiramisu, Red Velvet + Custom",
      "Đóng hộp WISH Size L kèm thìa ngôi sao",
    ],
    optionGroups: [
      {
        label: "Mẫu bánh (Design)",
        choices: [
          {
            id: "cat-white",
            label: "Mèo Trắng Sao Hồng",
            imageSrc: "/assets/products/cake-cat-white.png",
          },
          {
            id: "cat-black",
            label: "Mèo Đen Tai Xoắn",
            imageSrc: "/assets/products/cake-cat-black.png",
          },
          {
            id: "cat-star-cherry",
            label: "Mèo Sao Cherry",
            imageSrc: "/assets/products/cake-cat-star-white.jpg",
          },
          {
            id: "cat-rainbow",
            label: "Mèo Tie-Dye Nơ Hồng",
            imageSrc: "/assets/products/cake-cat-rainbow.jpg",
          },
          {
            id: "cat-glasses",
            label: "Mèo Kính Ngôi Sao",
            imageSrc: "/assets/products/cake-cat-glasses.jpg",
          },
        ],
      },
      {
        label: "Kích thước (Size)",
        choices: [
          { id: "12cm", label: "12cm (220.000đ)", overridePrice: 220000 },
          { id: "16cm", label: "16cm (380.000đ)", overridePrice: 380000 },
        ],
      },
      {
        label: "Dòng & Hương vị (Types & Flavor)",
        choices: [
          { id: "cheesecake", label: "Signature: Cheesecake" },
          { id: "tiramisu", label: "Signature: Tiramisu" },
          { id: "red-velvet", label: "Signature: Red Velvet" },
          { id: "custom", label: "Custom (+70.000đ)", priceDelta: 70000 },
        ],
      },
    ],
  },
  {
    id: "small-cakes",
    lineNumber: "05B",
    displayName: "Small Cakes",
    viName: "Bánh Kem Nhỏ Hằng Ngày (10cm)",
    category: "cakes",
    badgeText: "75.000đ+",
    priceRangeLabel: "75.000 – 150.000 VNĐ",
    basePrice: 115000,
    imageSrc: "/assets/products/cake-cat-black.png",
    images: [
      {
        src: "/assets/products/cake-cat-black.png",
        alt: "Bánh kem Mini 10cm Mèo Đen Tai Xoắn",
        variantTag: "Mèo Đen Mini 10cm",
      },
      {
        src: "/assets/products/cake-cat-white.png",
        alt: "Bánh kem Mini 10cm Mèo Trắng Sao Hồng",
        variantTag: "Mèo Trắng Mini 10cm",
      },
      {
        src: "/assets/products/cake-cat-star-white.jpg",
        alt: "Bánh kem Mini 10cm Mèo Sao Cherry",
        variantTag: "Mèo Sao Mini",
      },
    ],
    shortDesc:
      "Phiên bản bánh kem 10cm có sẵn mỗi ngày — ăn bánh bất cứ lúc nào bạn muốn tự thưởng.",
    fullDesc:
      "Small Cakes kích thước 10cm luôn có sẵn hằng ngày tại tủ bánh WISH, dành riêng cho những khoảnh khắc không cần dịp đặc biệt: ăn bánh khi vui, khi buồn, khi mệt hoặc chỉ đơn giản là lúc lên cơn thèm.",
    highlights: [
      "Kích thước 10cm gọn xinh — có sẵn hằng ngày",
      "Giá dễ tiếp cận: 75.000 – 150.000 VNĐ",
      "Đóng hộp WISH Size S tiện mang về",
    ],
    optionGroups: [
      {
        label: "Mẫu mini trong ngày (Daily Design)",
        choices: [
          {
            id: "mini-black-cat",
            label: "Mèo Đen Mini (115.000đ)",
            overridePrice: 115000,
            imageSrc: "/assets/products/cake-cat-black.png",
          },
          {
            id: "mini-white-cat",
            label: "Mèo Trắng Mini (125.000đ)",
            overridePrice: 125000,
            imageSrc: "/assets/products/cake-cat-white.png",
          },
          {
            id: "mini-classic",
            label: "Mini Daily Slice Box (75.000đ)",
            overridePrice: 75000,
            imageSrc: "/assets/products/cake-cat-white.png",
          },
          {
            id: "mini-custom",
            label: "Mèo Sao Mini Custom (150.000đ)",
            overridePrice: 150000,
            imageSrc: "/assets/products/cake-cat-star-white.jpg",
          },
        ],
      },
      {
        label: "Hương vị cốt bánh",
        choices: [
          { id: "cheesecake", label: "Cheesecake" },
          { id: "tiramisu", label: "Tiramisu" },
          { id: "red-velvet", label: "Red Velvet" },
        ],
      },
    ],
  },
];

export const MENU_SHELF_SECTIONS: MenuShelfSectionMeta[] = [
  {
    id: "cakes-big",
    titleVi: "BÁNH KEM - BÁNH SINH NHẬT",
    titleEn: "CELEBRATION & BIG CAKES",
    subtitleVi: "Bánh kem tạo hình nghệ thuật kích thước 12cm & 16cm",
    subtitleEn: "Hand-sculpted cat celebration cakes in 12cm & 16cm",
  },
  {
    id: "cakes-small",
    titleVi: "BÁNH KEM NHỎ",
    titleEn: "DAILY SMALL CAKES",
    subtitleVi: "Bánh kem 10cm có sẵn mỗi ngày — tự thưởng bất cứ lúc nào",
    subtitleEn: "Daily 10cm petite cakes ready to sweeten any moment",
  },
  {
    id: "combo",
    titleVi: "COMBO",
    titleEn: "CURATED GIFT COMBOS",
    subtitleVi: "Bộ đôi ngọt ngào ghép chuẩn từ 5 dòng bánh thủ công WISH",
    subtitleEn: "Thoughtful pairings crafted from our 5 artisan pastry lines",
  },
  {
    id: "baked-goods",
    titleVi: "BÁNH NƯỚNG",
    titleEn: "FRESH BAKED GOODS",
    subtitleVi: "Croissant, Cinnamon Roll, Cookie & Egg Tart nướng mới mỗi sáng",
    subtitleEn: "Croissant, Cinnamon Roll, Cookie & Egg Tart baked fresh daily",
  },
];

const CROISSANT_ITEM = WISHES_PRODUCTS.find((p) => p.id === "croissant")!;
const CINNAMON_ITEM = WISHES_PRODUCTS.find((p) => p.id === "cinnamon-roll")!;
const COOKIE_ITEM = WISHES_PRODUCTS.find((p) => p.id === "cookie")!;
const EGG_TART_ITEM = WISHES_PRODUCTS.find((p) => p.id === "egg-tart")!;

export const STOREFRONT_MENU_ITEMS: WishesProduct[] = [
  // ── 1. BÁNH KEM - BÁNH SINH NHẬT (4 cards) ──
  {
    id: "big-cat-white",
    lineNumber: "05A-1",
    displayName: "White Star Cat Cake",
    viName: "Bánh Kem Mèo Trắng Sao Hồng",
    cardTitle: "Bánh Kem Mèo Trắng Sao Hồng | ø12cm",
    cardTitleEn: "White Star Cat Cake | ø12cm",
    category: "cakes",
    shelfId: "cakes-big",
    statusTag: "NEW IN",
    badgeText: "220.000đ",
    priceRangeLabel: "220.000 – 450.000 VNĐ",
    basePrice: 220000,
    imageSrc: "/assets/products/cake-cat-white.png",
    images: [
      {
        src: "/assets/products/cake-cat-white.png",
        alt: "Bánh kem Mèo Trắng Sao Hồng | ø12cm",
        variantTag: "Mèo Trắng Sao Hồng",
      },
      {
        src: "/assets/products/cake-cat-star-white.jpg",
        alt: "Bánh kem tạo hình mèo sao pastel góc cận",
        variantTag: "Chi tiết sao pastel",
      },
      {
        src: "/assets/products/cake-cat-glasses.jpg",
        alt: "Bánh kem Mèo Kính Ngôi Sao trong bộ sưu tập WISH",
        variantTag: "Mèo Kính Ngôi Sao",
      },
    ],
    shortDesc: "Bánh kem tạo hình mèo trắng phủ kem bơ Pháp và sao hồng pastel.",
    fullDesc:
      "Tác phẩm bánh kem tạo hình chú mèo trắng tai nhọn đặc trưng nhà WISH, phủ kem tươi bơ Pháp béo mịn và điểm xuyết sao hồng pastel. Chọn size 12cm hoặc 16cm cùng cốt bánh Cheesecake, Tiramisu hoặc Red Velvet.",
    fullDescEn:
      "WISH's iconic hand-piped White Star Cat celebration cake with silky French buttercream and pastel stars. Available in 12cm or 16cm with Cheesecake, Tiramisu, Red Velvet, or Custom styling.",
    highlights: [
      "Kích thước tiêu chuẩn: 12cm (220.000đ) hoặc 16cm (380.000đ)",
      "3 cốt bánh Signature: Cheesecake, Tiramisu, Red Velvet + Custom",
      "Đóng hộp Ngôi Nhà WISH Size L kèm Thìa Ngôi Sao",
    ],
    notes: [
      "Bảo quản lạnh ở 2°C – 6°C và dùng ngon nhất trong 48 giờ. Đặt trước 4 tiếng đối với phiên bản Custom.",
    ],
    optionGroups: [
      {
        label: "Kích thước (Size)",
        labelEn: "Cake Size",
        choices: [
          { id: "12cm", label: "ø12cm — 220.000đ", overridePrice: 220000 },
          { id: "16cm", label: "ø16cm — 380.000đ", overridePrice: 380000 },
        ],
      },
      {
        label: "Hương vị cốt bánh (Flavor)",
        labelEn: "Cake Flavor",
        choices: [
          { id: "cheesecake", label: "Signature: Cheesecake" },
          { id: "tiramisu", label: "Signature: Tiramisu" },
          { id: "red-velvet", label: "Signature: Red Velvet" },
          { id: "custom", label: "Custom (+70.000đ)", priceDelta: 70000 },
        ],
      },
    ],
  },
  {
    id: "big-cat-black",
    lineNumber: "05A-2",
    displayName: "Black Swirl Cat Cake",
    viName: "Bánh Kem Mèo Đen Tai Xoắn",
    cardTitle: "Bánh Kem Mèo Đen Tai Xoắn | ø12cm",
    cardTitleEn: "Black Swirl Cat Cake | ø12cm",
    category: "cakes",
    shelfId: "cakes-big",
    statusTag: "SIGNATURE",
    badgeText: "240.000đ",
    priceRangeLabel: "240.000 – 450.000 VNĐ",
    basePrice: 240000,
    imageSrc: "/assets/products/cake-cat-black.png",
    images: [
      {
        src: "/assets/products/cake-cat-black.png",
        alt: "Bánh kem Mèo Đen Tai Xoắn hồng cá tính",
        variantTag: "Mèo Đen Tai Xoắn",
      },
      {
        src: "/assets/products/cake-cat-white.png",
        alt: "So sánh cùng phiên bản Mèo Trắng Sao Hồng",
        variantTag: "Đôi Mèo WISH",
      },
      {
        src: "/assets/products/cake-cat-rainbow.jpg",
        alt: "Bánh kem Mèo Tie-Dye Nơ Hồng rực rỡ",
        variantTag: "Mèo Tie-Dye Nơ Hồng",
      },
    ],
    shortDesc: "Bánh kem Mèo Đen huyền bí với tai xoắn hồng Y2K và viền sò xanh pastel.",
    fullDesc:
      "Thiết kế Mèo Đen cá tính phủ lớp kem cacao đen tuyền mượt mà, nhấn nhá tai kem xoắn hồng rực rỡ và đường viền sò xanh bơ tươi — điểm nhấn khó quên trên mọi bàn tiệc sinh nhật.",
    fullDescEn:
      "Bold black cocoa buttercream sculpted into WISH's playful Y2K cat silhouette with hot pink swirl ears and sky-blue piped scallops.",
    highlights: [
      "Màu đen cacao tự nhiên ít ngọt, hòa quyện vị béo nhẹ của kem tươi",
      "Tùy chọn kích thước 12cm & 16cm cùng 3 vị cốt bánh Signature",
      "Kèm thiệp điều ước WISH & bộ nến sao pastel",
    ],
    notes: [
      "Bảo quản ngăn mát tủ lạnh ngay sau khi nhận bánh; dùng thìa ngôi sao kèm hộp để thưởng thức trọn vẹn.",
    ],
    optionGroups: [
      {
        label: "Kích thước (Size)",
        labelEn: "Cake Size",
        choices: [
          { id: "12cm", label: "ø12cm — 240.000đ", overridePrice: 240000 },
          { id: "16cm", label: "ø16cm — 390.000đ", overridePrice: 390000 },
        ],
      },
      {
        label: "Hương vị cốt bánh (Flavor)",
        labelEn: "Cake Flavor",
        choices: [
          { id: "tiramisu", label: "Signature: Tiramisu" },
          { id: "cheesecake", label: "Signature: Cheesecake" },
          { id: "red-velvet", label: "Signature: Red Velvet" },
          { id: "custom", label: "Custom (+60.000đ)", priceDelta: 60000 },
        ],
      },
    ],
  },
  {
    id: "big-cat-star-cherry",
    lineNumber: "05A-3",
    displayName: "Cherry Star Cat Cake",
    viName: "Bánh Kem Mèo Sao Cherry",
    cardTitle: "Bánh Kem Mèo Sao Cherry | ø16cm",
    cardTitleEn: "Cherry Star Cat Cake | ø16cm",
    category: "cakes",
    shelfId: "cakes-big",
    statusTag: "NEW IN",
    badgeText: "380.000đ",
    priceRangeLabel: "280.000 – 450.000 VNĐ",
    basePrice: 380000,
    imageSrc: "/assets/products/cake-cat-star-white.jpg",
    images: [
      {
        src: "/assets/products/cake-cat-star-white.jpg",
        alt: "Bánh kem Mèo Sao Cherry trang trí airbrush hồng vàng",
        variantTag: "Mèo Sao Cherry",
      },
      {
        src: "/assets/products/cake-cat-glasses.jpg",
        alt: "Phiên bản Mèo Kính Ngôi Sao nghệ thuật",
        variantTag: "Mèo Kính Ngôi Sao",
      },
    ],
    shortDesc: "Phiên bản tiệc lớn ø16cm phun airbrush sao neon kèm trái cherry mọng nước.",
    fullDesc:
      "Bánh kem sinh nhật cỡ lớn 16cm nổi bật với kỹ thuật phun màu airbrush ngôi sao nhiều tầng, vương miện kem xoáy xanh cam cùng trái cherry đỏ căng mọng ở đỉnh bánh.",
    fullDescEn:
      "Celebration 16cm statement cake finished with neon airbrushed star motifs, piped pastel ribbons, and a glossy red maraschino cherry crown.",
    highlights: [
      "Kích thước lớn ø16cm phù hợp 6–10 người thưởng thức",
      "Kỹ thuật airbrush tạo hình ngôi sao chuyển sắc sống động",
      "Kèm đầy đủ hộp Size L, thìa ngôi sao và bộ nến WISH",
    ],
    optionGroups: [
      {
        label: "Kích thước (Size)",
        labelEn: "Cake Size",
        choices: [
          { id: "16cm", label: "ø16cm — 380.000đ", overridePrice: 380000 },
          { id: "12cm", label: "ø12cm — 280.000đ", overridePrice: 280000 },
        ],
      },
      {
        label: "Hương vị cốt bánh (Flavor)",
        labelEn: "Cake Flavor",
        choices: [
          { id: "red-velvet", label: "Signature: Red Velvet" },
          { id: "cheesecake", label: "Signature: Cheesecake" },
          { id: "tiramisu", label: "Signature: Tiramisu" },
          { id: "custom", label: "Custom (+70.000đ)", priceDelta: 70000 },
        ],
      },
    ],
  },
  {
    id: "big-cat-rainbow",
    lineNumber: "05A-4",
    displayName: "Tie-Dye Bow Cat Cake",
    viName: "Bánh Kem Mèo Tie-Dye Nơ Hồng",
    cardTitle: "Bánh Kem Mèo Tie-Dye Nơ Hồng | ø12cm",
    cardTitleEn: "Tie-Dye Bow Cat Cake | ø12cm",
    category: "cakes",
    shelfId: "cakes-big",
    statusTag: "SIGNATURE",
    badgeText: "260.000đ",
    priceRangeLabel: "260.000 – 450.000 VNĐ",
    basePrice: 260000,
    imageSrc: "/assets/products/cake-cat-rainbow.jpg",
    images: [
      {
        src: "/assets/products/cake-cat-rainbow.jpg",
        alt: "Bánh kem Mèo Tie-Dye Nơ Hồng pastel rực rỡ",
        variantTag: "Mèo Tie-Dye Nơ Hồng",
      },
      {
        src: "/assets/products/cake-cat-glasses.jpg",
        alt: "Mèo Kính Ngôi Sao cùng bộ sưu tập tiệc",
        variantTag: "Mèo Kính Ngôi Sao",
      },
    ],
    shortDesc: "Sắc màu tie-dye cầu vồng pastel kết hợp cặp nơ lụa hồng rực rỡ trên đôi tai mèo.",
    fullDesc:
      "Bánh kem tạo hình đậm tinh thần Y2K Sweetcore: nền kem loang màu tie-dye hồng-xanh-vàng mộng mơ, đính đôi cánh thiên thần ngọc trai và hai chiếc nơ lụa hồng WISH.",
    fullDescEn:
      "Dreamy rainbow tie-dye pastel frosting crowned with twin silk pink bows and pearlescent fondant angel wings.",
    highlights: [
      "Bảng màu tie-dye thủ công độc bản cho từng chiếc bánh",
      "3 cốt bánh Signature (Cheesecake / Tiramisu / Red Velvet)",
      "Có thể nâng cấp kích thước 16cm hoặc tùy biến màu sắc",
    ],
    optionGroups: [
      {
        label: "Kích thước (Size)",
        labelEn: "Cake Size",
        choices: [
          { id: "12cm", label: "ø12cm — 260.000đ", overridePrice: 260000 },
          { id: "16cm", label: "ø16cm — 410.000đ", overridePrice: 410000 },
        ],
      },
      {
        label: "Hương vị cốt bánh (Flavor)",
        labelEn: "Cake Flavor",
        choices: [
          { id: "cheesecake", label: "Signature: Cheesecake" },
          { id: "red-velvet", label: "Signature: Red Velvet" },
          { id: "tiramisu", label: "Signature: Tiramisu" },
          { id: "custom", label: "Custom (+40.000đ)", priceDelta: 40000 },
        ],
      },
    ],
  },

  // ── 2. BÁNH KEM NHỎ — 10cm Daily (4 cards) ──
  {
    id: "small-cat-black",
    lineNumber: "05B-1",
    displayName: "Petite Black Cat Cake",
    viName: "Bánh Kem Mèo Đen Mini",
    cardTitle: "Bánh Kem Mèo Đen Mini | ø10cm",
    cardTitleEn: "Petite Black Cat Cake | ø10cm",
    category: "cakes",
    shelfId: "cakes-small",
    statusTag: "SIGNATURE",
    badgeText: "115.000đ",
    priceRangeLabel: "115.000 VNĐ",
    basePrice: 115000,
    imageSrc: "/assets/products/cake-cat-black.png",
    images: [
      {
        src: "/assets/products/cake-cat-black.png",
        alt: "Bánh kem mini 10cm Mèo Đen Tai Xoắn",
        variantTag: "Mini ø10cm",
      },
      {
        src: "/assets/products/cake-cat-star-white.jpg",
        alt: "Bánh kem Mini 10cm Mèo Sao Cherry",
        variantTag: "Mèo Sao Mini",
      },
    ],
    shortDesc: "Bánh kem size 10cm có sẵn mỗi ngày dành cho một buổi chiều tự thưởng.",
    fullDesc:
      "Phiên bản thu nhỏ 10cm gọn xinh của chiếc bánh Mèo Đen Tai Xoắn, luôn có sẵn hằng ngày trong tủ bánh WISH để bạn tự thưởng cho mình bất cứ lúc nào thèm ngọt.",
    fullDescEn:
      "A petite 10cm daily edition of our signature Black Swirl Cat cake—baked fresh every morning for spontaneous self-treats.",
    highlights: [
      "Kích thước 10cm (1–2 người ăn), có sẵn hằng ngày tại Gò Vấp",
      "Đóng hộp WISH Size S khay vàng chanh kèm Thìa Ngôi Sao",
    ],
    optionGroups: [
      {
        label: "Hương vị cốt bánh (Flavor)",
        labelEn: "Cake Flavor",
        choices: [
          { id: "tiramisu", label: "Tiramisu" },
          { id: "cheesecake", label: "Cheesecake" },
          { id: "red-velvet", label: "Red Velvet" },
        ],
      },
    ],
  },
  {
    id: "small-cat-white",
    lineNumber: "05B-2",
    displayName: "Petite White Cat Cake",
    viName: "Bánh Kem Mèo Trắng Mini",
    cardTitle: "Bánh Kem Mèo Trắng Mini | ø10cm",
    cardTitleEn: "Petite White Cat Cake | ø10cm",
    category: "cakes",
    shelfId: "cakes-small",
    statusTag: "NEW IN",
    badgeText: "125.000đ",
    priceRangeLabel: "125.000 VNĐ",
    basePrice: 125000,
    imageSrc: "/assets/products/cake-cat-white.png",
    images: [
      {
        src: "/assets/products/cake-cat-white.png",
        alt: "Bánh kem mini 10cm Mèo Trắng Sao Hồng",
        variantTag: "Mini ø10cm",
      },
      {
        src: "/assets/products/cake-cat-glasses.jpg",
        alt: "Bánh kem Mini 10cm Mèo Kính Sao",
        variantTag: "Mèo Kính Mini",
      },
    ],
    shortDesc: "Mèo trắng sao hồng cỡ nhỏ 10cm — ngọt dịu kem tươi bơ Pháp mỗi ngày.",
    fullDesc:
      "Chiếc bánh kem nhỏ 10cm chuẩn form tạo hình mèo trắng sao hồng với cốt bánh mềm ẩm và lớp kem tươi thanh nhẹ, gói gọn trong chiếc hộp ngôi nhà Size S.",
    fullDescEn:
      "Daily 10cm White Star Cat cake layered with airy vanilla cream and nestled in WISH's lemon-yellow window box.",
    highlights: [
      "Có sẵn mỗi ngày (Available Daily) — giao nhanh trong ngày",
      "Lựa chọn 3 cốt bánh chuẩn vị WISH",
    ],
    optionGroups: [
      {
        label: "Hương vị cốt bánh (Flavor)",
        labelEn: "Cake Flavor",
        choices: [
          { id: "cheesecake", label: "Cheesecake" },
          { id: "tiramisu", label: "Tiramisu" },
          { id: "red-velvet", label: "Red Velvet" },
        ],
      },
    ],
  },
  {
    id: "small-cat-glasses",
    lineNumber: "05B-3",
    displayName: "Star Glasses Mini Cat",
    viName: "Bánh Kem Mèo Kính Sao Mini",
    cardTitle: "Bánh Kem Mèo Kính Sao Mini | ø10cm",
    cardTitleEn: "Star Glasses Mini Cat | ø10cm",
    category: "cakes",
    shelfId: "cakes-small",
    statusTag: "NEW IN",
    badgeText: "150.000đ",
    priceRangeLabel: "150.000 VNĐ",
    basePrice: 150000,
    imageSrc: "/assets/products/cake-cat-glasses.jpg",
    images: [
      {
        src: "/assets/products/cake-cat-glasses.jpg",
        alt: "Bánh kem Mèo Kính Ngôi Sao 10cm cá tính",
        variantTag: "Mèo Kính Sao",
      },
      {
        src: "/assets/products/cake-cat-rainbow.jpg",
        alt: "Phiên bản màu pastel nổi bật",
        variantTag: "Pastel Mix",
      },
    ],
    shortDesc: "Phiên bản mini 10cm với cặp kính ngôi sao Y2K nổi bật làm quà tặng cực chất.",
    fullDesc:
      "Mẫu bánh Small Cake phiên bản giới hạn hằng ngày với cặp kính ngôi sao đỏ rực rỡ, xoáy màu xanh vàng vui mắt và đôi nến điều ước — lựa chọn tinh nghịch để tặng bạn thân.",
    fullDescEn:
      "Playful 10cm cake featuring sculpted Y2K star sunglasses, hand-painted swirls, and wish candles ready for gifting.",
    highlights: [
      "Thiết kế Mèo Kính Sao ấn tượng — chụp ảnh check-in cực xinh",
      "Giá ưu đãi dòng Small Cakes Custom: 150.000đ",
    ],
    optionGroups: [
      {
        label: "Hương vị cốt bánh (Flavor)",
        labelEn: "Cake Flavor",
        choices: [
          { id: "red-velvet", label: "Red Velvet" },
          { id: "cheesecake", label: "Cheesecake" },
          { id: "tiramisu", label: "Tiramisu" },
        ],
      },
    ],
  },
  {
    id: "small-daily-box",
    lineNumber: "05B-4",
    displayName: "Daily Petite Treat Cake",
    viName: "Bánh Kem Mini Tự Thưởng",
    cardTitle: "Bánh Kem Mini Tự Thưởng | ø10cm",
    cardTitleEn: "Daily Petite Treat Cake | ø10cm",
    category: "cakes",
    shelfId: "cakes-small",
    statusTag: "SIGNATURE",
    badgeText: "75.000đ",
    priceRangeLabel: "75.000 VNĐ",
    basePrice: 75000,
    imageSrc: "/assets/products/cake-cat-star-white.jpg",
    images: [
      {
        src: "/assets/products/cake-cat-star-white.jpg",
        alt: "Bánh kem Mini Tự Thưởng 75.000đ có sẵn hằng ngày",
        variantTag: "Daily Box 75k",
      },
      {
        src: "/assets/products/cake-cat-white.png",
        alt: "Tùy chọn kem trắng sao pastel",
        variantTag: "Vani Sao Pastel",
      },
    ],
    shortDesc: "Phần bánh kem nhỏ gọn 75.000đ — không cần dịp đặc biệt, thích là ăn ngay.",
    fullDesc:
      "Dành riêng cho triết lý 'The Sweet Revenge of an Adult' của WISH: phần bánh kem 10cm nhẹ nhàng với giá chỉ 75.000đ để bạn ghé lấy nhanh sau giờ tan làm.",
    fullDescEn:
      "Embodying WISH's philosophy 'no occasion needed to treat yourself'—our accessible 75,000 VND daily mini cake box.",
    highlights: [
      "Khẩu phần gọn vừa 1 người thưởng thức, mức giá thân thiện 75.000đ",
      "Sẵn sàng đóng gói nhanh chóng với thìa ngôi sao",
    ],
    optionGroups: [
      {
        label: "Hương vị cốt bánh (Flavor)",
        labelEn: "Cake Flavor",
        choices: [
          { id: "cheesecake", label: "Cheesecake" },
          { id: "tiramisu", label: "Tiramisu" },
          { id: "red-velvet", label: "Red Velvet" },
        ],
      },
    ],
  },

  // ── 3. COMBO — Strict combinations of WISH's 5 core pastry lines (4 cards) ──
  {
    id: "combo-tra-chieu",
    lineNumber: "C-01",
    displayName: "Afternoon Tea Combo",
    viName: "Combo Trà Chiều (Croissant + Egg Tart)",
    cardTitle: "Combo Trà Chiều (Croissant + Egg Tart)",
    cardTitleEn: "Afternoon Tea Combo (Croissant + Egg Tart)",
    category: "combo",
    shelfId: "combo",
    statusTag: "NEW IN",
    comboPairImages: [
      "/assets/products/croissant-pink.png",
      "/assets/products/egg-tart-plate.jpg",
    ],
    badgeText: "75.000đ",
    priceRangeLabel: "75.000 VNĐ",
    basePrice: 75000,
    imageSrc: "/assets/products/croissant-plate.jpg",
    images: [
      {
        src: "/assets/products/croissant-plate.jpg",
        alt: "Croissant bơ Pháp giòn rụm trong Combo Trà Chiều",
        variantTag: "1 Croissant",
      },
      {
        src: "/assets/products/egg-tart-plate.jpg",
        alt: "Egg Tart kem trứng nướng vàng giòn",
        variantTag: "1 Egg Tart",
      },
    ],
    shortDesc: "1 Croissant ngàn lớp + 1 Egg Tart tùy chọn hương vị — tiết kiệm hơn cho buổi trà chiều.",
    fullDesc:
      "Bộ đôi bánh nướng kinh điển kết hợp giữa Croissant bơ Pháp ngàn lớp và chiếc Egg Tart kem trứng nướng thơm lừng, đóng trong hộp quà pastry Size M giữ trọn độ giòn.",
    fullDescEn:
      "Our crisp French-butter Croissant paired with one baked-to-order Egg Tart in your choice of 8 flavors, packed warm in our Size M pastry box.",
    highlights: [
      "Gồm: 01 Croissant (Tùy chọn sốt Vani/Sô-cô-la) + 01 Egg Tart (Chọn 8 vị)",
      "Tiết kiệm hơn so với mua lẻ — đóng hộp WISH Size M chỉn chu",
    ],
    optionGroups: [
      {
        label: "Nhân & Sốt Croissant",
        labelEn: "Croissant Option",
        choices: [
          { id: "none-vani", label: "Không nhân + Sốt Kem Vani", overridePrice: 75000 },
          { id: "vani-cream", label: "Nhân Vani + Sốt Vani (+10.000đ)", overridePrice: 85000 },
          { id: "choco-cream", label: "Nhân Sô-cô-la + Sốt Sô-cô-la (+10.000đ)", overridePrice: 85000 },
        ],
      },
      {
        label: "Hương vị Egg Tart",
        labelEn: "Egg Tart Flavor",
        choices: EGG_TART_ITEM.optionGroups[0].choices,
      },
    ],
  },
  {
    id: "combo-que-ngot",
    lineNumber: "C-02",
    displayName: "Sweet Cinnamon & Bear Combo",
    viName: "Combo Quế Ngọt (Cinnamon Roll + Cookie Gấu)",
    cardTitle: "Combo Quế Ngọt (Cinnamon Roll + Cookie Gấu)",
    cardTitleEn: "Sweet Cinnamon & Bear Combo",
    category: "combo",
    shelfId: "combo",
    statusTag: "SIGNATURE",
    comboPairImages: [
      "/assets/products/cinnamon-roll-stars.png",
      "/assets/products/cookie-bear-blanket.png",
    ],
    badgeText: "85.000đ",
    priceRangeLabel: "85.000 VNĐ",
    basePrice: 85000,
    imageSrc: "/assets/products/cinnamon-roll-stars.png",
    images: [
      {
        src: "/assets/products/cinnamon-roll-stars.png",
        alt: "Bánh cuộn quế cốm sao pastel ấm nóng",
        variantTag: "1 Cinnamon Roll",
      },
      {
        src: "/assets/products/cookie-bear-blanket.png",
        alt: "Cookie Gấu Ngủ Đắp Chăn xanh hồng",
        variantTag: "1 Cookie Gấu",
      },
    ],
    shortDesc: "1 Bánh Cuộn Quế phủ kem ấm + 1 Cookie Gấu Ngủ đắp chăn cực dễ thương.",
    fullDesc:
      "Sự hòa quyện giữa vị quế nồng ấm phủ icing Vani/Sô-cô-la cùng chiếc bánh quy Gấu Ngủ Đắp Chăn giòn bơ — món quà nhỏ hoàn hảo để làm ngọt lòng người thương.",
    fullDescEn:
      "One warm glazed Cinnamon Roll paired with our signature Sleeping Bear Blanket Cookie—ready for cozy afternoon cravings or thoughtful gifting.",
    highlights: [
      "Gồm: 01 Cinnamon Roll + 01 Cookie Tạo Hình Gấu Ngủ Đắp Chăn",
      "Lựa chọn lớp icing Kem Vani hoặc Kem Sô-cô-la",
    ],
    optionGroups: [
      {
        label: "Kem phủ Cinnamon Roll",
        labelEn: "Cinnamon Roll Glaze",
        choices: CINNAMON_ITEM.optionGroups[0].choices,
      },
      {
        label: "Mẫu Cookie chọn kèm",
        labelEn: "Cookie Choice",
        choices: [
          { id: "bear-blanket", label: "Gấu Ngủ Đắp Chăn" },
          { id: "star-swirl", label: "Sao Vàng & Gấu Tím" },
          { id: "seasalt-choco", label: "Sô-cô-la Muối Biển" },
        ],
      },
    ],
  },
  {
    id: "combo-tu-thuong",
    lineNumber: "C-03",
    displayName: "Self-Reward Bento Combo",
    viName: "Combo Tự Thưởng (Bánh Mini + Egg Tart)",
    cardTitle: "Combo Tự Thưởng (Bánh Mini 10cm + Egg Tart)",
    cardTitleEn: "Self-Reward Combo (Mini Cake + Egg Tart)",
    category: "combo",
    shelfId: "combo",
    statusTag: "SIGNATURE",
    comboPairImages: [
      "/assets/products/cake-cat-black.png",
      "/assets/products/egg-tart-tray.jpg",
    ],
    badgeText: "135.000đ",
    priceRangeLabel: "135.000 VNĐ",
    basePrice: 135000,
    imageSrc: "/assets/products/cake-cat-black.png",
    images: [
      {
        src: "/assets/products/cake-cat-black.png",
        alt: "Bánh kem Mini 10cm Mèo Đen",
        variantTag: "1 Bánh Mini 10cm",
      },
      {
        src: "/assets/products/egg-tart-tray.jpg",
        alt: "Bánh Egg Tart mới nướng vàng giòn",
        variantTag: "1 Egg Tart",
      },
    ],
    shortDesc: "1 Bánh Kem Mini 10cm + 1 Egg Tart nóng giòn — gói trọn niềm vui sau giờ tan làm.",
    fullDesc:
      "Set bánh tự thưởng được yêu thích nhất tại WISH Gò Vấp: một chiếc bánh kem mini 10cm tạo hình mèo xinh xắn đi cùng một chiếc Egg Tart kem trứng nướng cháy cạnh.",
    fullDescEn:
      "WISH's fan-favorite after-work box combining a 10cm Petite Cat Cake with a freshly baked Pastel de Nata Egg Tart.",
    highlights: [
      "Gồm: 01 Small Cake 10cm + 01 Egg Tart hương vị tự chọn",
      "Tặng kèm Thìa Ngôi Sao & Thiệp điều ước WISH",
    ],
    optionGroups: [
      {
        label: "Mẫu Bánh Mini 10cm",
        labelEn: "Mini Cake Design",
        choices: [
          { id: "black-cat", label: "Mèo Đen Tai Xoắn (Cheesecake / Tiramisu)", overridePrice: 135000 },
          { id: "white-cat", label: "Mèo Trắng Sao Hồng", overridePrice: 145000 },
        ],
      },
      {
        label: "Hương vị Egg Tart",
        labelEn: "Egg Tart Flavor",
        choices: EGG_TART_ITEM.optionGroups[0].choices,
      },
    ],
  },
  {
    id: "combo-tiec-meo",
    lineNumber: "C-04",
    displayName: "Cat Party Celebration Combo",
    viName: "Combo Tiệc Mèo (Bánh Kem 12cm + 2 Croissant)",
    cardTitle: "Combo Tiệc Mèo (Bánh Kem 12cm + 2 Croissant)",
    cardTitleEn: "Party Combo (12cm Cake + 2 Croissants)",
    category: "combo",
    shelfId: "combo",
    statusTag: "NEW IN",
    comboPairImages: [
      "/assets/products/cake-cat-white.png",
      "/assets/products/croissant-pink.png",
    ],
    badgeText: "320.000đ",
    priceRangeLabel: "320.000 VNĐ",
    basePrice: 320000,
    imageSrc: "/assets/products/cake-cat-white.png",
    images: [
      {
        src: "/assets/products/cake-cat-white.png",
        alt: "Bánh kem sinh nhật ø12cm",
        variantTag: "Bánh Kem ø12cm",
      },
      {
        src: "/assets/products/croissant-tray.jpg",
        alt: "Hai chiếc Croissant bơ Pháp ngàn lớp",
        variantTag: "2 Croissant",
      },
    ],
    shortDesc: "1 Big Cake ø12cm + 2 Croissant bơ Pháp — chuẩn bị tiệc sinh nhật gọn lẹ cho nhóm bạn.",
    fullDesc:
      "Bộ tiệc sinh nhật hoàn chỉnh từ WISH gồm một chiếc Big Cake Mèo 12cm cùng 2 chiếc Croissant ngàn lớp bơ Pháp. Tặng đầy đủ hộp Size L, thìa ngôi sao, nến và thiệp chúc.",
    fullDescEn:
      "Complete celebration bundle featuring one 12cm Big Cat Cake and two golden French-butter Croissants, packed with House Box, star spoons & candles.",
    highlights: [
      "Gồm: 01 Big Cake ø12cm + 02 Croissant Thủ Công",
      "Đầy đủ bộ phụ kiện tiệc sinh nhật WISH miễn phí",
    ],
    optionGroups: [
      {
        label: "Hương vị Bánh Kem 12cm",
        labelEn: "Celebration Cake Flavor",
        choices: [
          { id: "cheesecake", label: "Signature: Cheesecake" },
          { id: "tiramisu", label: "Signature: Tiramisu" },
          { id: "red-velvet", label: "Signature: Red Velvet" },
        ],
      },
      {
        label: "Nhân 2 Croissant kèm",
        labelEn: "Croissant Fill-in",
        choices: [
          { id: "vanilla", label: "Nhân Kem Vani", overridePrice: 320000 },
          { id: "chocolate", label: "Nhân Kem Sô-cô-la", overridePrice: 320000 },
          { id: "none", label: "Không nhân nguyên bản", overridePrice: 300000 },
        ],
      },
    ],
  },

  // ── 4. BÁNH NƯỚNG — Exact 4 baked lines from thong tin banh.docx (4 cards) ──
  {
    ...CROISSANT_ITEM,
    cardTitle: "Croissant Bơ Pháp Thủ Công | Ngàn Lớp",
    cardTitleEn: "Artisanal French Butter Croissant",
    shelfId: "baked-goods",
    statusTag: "SIGNATURE",
    fullDescEn:
      "Crescent-shaped laminated pastry fermented with natural yeast and folded repeatedly with French butter for crisp honeycomb layers, paired with your choice of cream fill-in & sauce.",
  },
  {
    ...CINNAMON_ITEM,
    cardTitle: "Cinnamon Roll Cốm Sao Pastel | Nóng Giòn",
    cardTitleEn: "Pastel Star Cinnamon Roll",
    shelfId: "baked-goods",
    statusTag: "NEW IN",
    fullDescEn:
      "Fluffy fermented dough swirled with aromatic cinnamon, butter, and sugar, served warm with smooth Vanilla or Chocolate icing and pastel star sprinkles.",
  },
  {
    ...COOKIE_ITEM,
    cardTitle: "Cookie Tạo Hình Gấu & Sao | Thủ Công",
    cardTitleEn: "Artisanal Bear & Star Cookies",
    shelfId: "baked-goods",
    statusTag: "SIGNATURE",
    fullDescEn:
      "Small-batch handcrafted cookies available from crisp & crunchy to soft & chewy—featuring iconic Sleeping Bear, Twin Bear, Star Swirl, and Sea-Salt Chocolate designs.",
  },
  {
    ...EGG_TART_ITEM,
    cardTitle: "Egg Tart Kem Trứng | 8 Hương Vị",
    cardTitleEn: "Flaky Egg Tart | 8 Flavors",
    shelfId: "baked-goods",
    statusTag: "SIGNATURE",
    fullDescEn:
      "Blistered golden puff pastry shells cradling silky baked egg custard across 8 irresistible flavors from Classic Custard & Pastel de Nata to Matcha & Cheese.",
  },
];

export const BRAND_STORY_DOC = {
  intro:
    "WISH là tiệm bánh pastry thủ công chuyên về bánh kem nghệ thuật, cookie, cinnamon roll, egg tart và croissant. Tên gọi WISH mang ý nghĩa là những điều ước, thể hiện mong muốn biến những niềm vui nhỏ bé trong cuộc sống thành hiện thực qua từng chiếc bánh ngọt.",
  story:
    "WISH tin rằng những điều ước không nhất thiết phải là những ước mơ lớn lao. Đôi khi, một điều ước đơn giản chỉ là chiếc bánh bạn đang thèm, một hương vị gợi nhớ ký ức thân thương hay một món quà ngọt ngào dành tặng người mình yêu quý.",
  bigIdea: {
    title: "Wish for Every Sweet Moment",
    subtitle: "The Sweet Revenge of an Adult",
    insight:
      "Khi còn nhỏ, ta thường phải chờ người lớn đồng ý, chờ có tiền hoặc chờ đúng dịp mới được ăn chiếc bánh mình thích. Khi trưởng thành, ta có quyền tự quyết định — nhưng đôi khi vẫn giữ thói quen trì hoãn niềm vui của chính mình.",
    creativeIdea:
      "Màn trả thù ngọt ngào của người lớn: tự trao cho mình những điều ngọt ngào mà tuổi thơ từng phải chờ đợi.",
    keyMessage:
      "Bạn không cần một lý do để tự thưởng cho bản thân. Hãy ăn bánh khi vui, khi buồn, khi mệt, hay đơn giản chỉ là lúc thèm bánh.",
  },
  directions: [
    "Sản phẩm bánh thủ công, nướng tươi mới mỗi ngày.",
    "Hương vị sáng tạo, kết hợp hài hòa giữa sự quen thuộc và mới lạ.",
    "Hình thức sản phẩm được chăm chút tỉ mỉ, mang tính thẩm mỹ cao.",
  ],
  coreValues: [
    {
      en: "Creativity",
      vi: "Sáng tạo",
      desc: "Không ngừng khám phá hương vị, kết cấu và ý tưởng trang trí mới.",
      dotClass: "bg-[#FF2E9B]",
    },
    {
      en: "Craftsmanship",
      vi: "Tay nghề thủ công",
      desc: "Chú trọng sự tỉ mỉ và chỉn chu trong từng chiếc bánh.",
      dotClass: "bg-[#00E5FF]",
    },
    {
      en: "Freshness",
      vi: "Sự tươi mới",
      desc: "Mang đến những mẻ bánh mới ra lò mỗi ngày, giữ trọn hương vị.",
      dotClass: "bg-[#CEFF05]",
    },
    {
      en: "Delight",
      vi: "Sự hân hoan",
      desc: "Tạo nên những niềm vui nhỏ bé qua trải nghiệm thưởng thức bánh.",
      dotClass: "bg-[#FFF96D]",
    },
  ],
  personalities: [
    { en: "Warm", vi: "Ấm áp", desc: "Thân thiện, gần gũi và dễ chịu." },
    { en: "Thoughtful", vi: "Tận tâm", desc: "Chú trọng từng chi tiết nhỏ nhất." },
    { en: "Playful", vi: "Vui tươi & Diệu kỳ", desc: "Đánh thức sự tò mò và niềm vui bất ngờ." },
    { en: "Charming", vi: "Duyên dáng", desc: "Ngọt ngào kết hợp thẩm mỹ tinh tế." },
  ],
  craftHighlights: [
    {
      badge: "01 • Nghệ Thuật Tạo Hình",
      title: "Visual Cake Artistry",
      viTitle: "Nghệ thuật trang trí bánh kem",
      desc: "WISH biến bánh kem thành những tác phẩm nghệ thuật ăn được với tạo hình chú mèo độc đáo, sắc màu pop-pastel rạng rỡ và dễ ghi nhớ ngay từ ánh nhìn đầu tiên.",
    },
    {
      badge: "02 • Đa Tầng Hương Vị",
      title: "Flavor Experiences",
      viTitle: "Trải nghiệm hương vị đa tầng",
      desc: "Kết hợp những hương vị mới lạ, độ giòn – mềm tương phản và nguyên liệu tuyển chọn trong từng chiếc bánh nướng mỗi sáng.",
    },
  ],
  storyMoments: [
    {
      tag: "Khoảnh Khắc 01",
      title: "After Work",
      viTitle: "Sau giờ tan làm mệt mỏi",
      setting: "Góc bàn nhỏ tại nhà",
      summary:
        "Trở về nhà sau một ngày dài tất bật cùng chiếc hộp bánh WISH trên tay. Chỉ một ánh nhìn qua ô cửa sổ hộp bánh xinh xắn cũng đủ làm dịu lại mọi mệt nhoài.",
      notes: [
        "Mở nắp hộp ngôi nhà hồng & xanh dịu mắt.",
        "Thưởng thức miếng bánh đầu tiên khi vừa về tới nhà.",
      ],
    },
    {
      tag: "Khoảnh Khắc 02",
      title: "A Wish Come True",
      viTitle: "Điều ước ngọt ngào thành hiện thực",
      setting: "Gian bếp đầy sắc màu của WISH",
      summary:
        "Bột mì mịn, kem tươi đánh bông và những hạt cốm ngôi sao lấp lánh hòa quyện tạo nên chiếc bánh kem đúng như điều bạn hằng mong.",
      notes: [
        "Trang trí thủ công từng đường kem & cốm sao pastel.",
        "Đặt gọn ghẽ vào hộp quà WISH kèm thìa ngôi sao.",
      ],
    },
    {
      tag: "Khoảnh Khắc 03",
      title: "Enjoy The Moment",
      viTitle: "Tự thưởng cho chính mình",
      setting: "Hiện tại — Tự do tận hưởng",
      summary:
        "Không cần chờ dịp lễ hay sự cho phép của ai — chiếc bánh hôm nay là món quà nhỏ bạn tự trao cho chính mình.",
      notes: [
        "You don't need a reason to treat yourself.",
        "Ăn bánh khi vui, khi mệt, hoặc đơn giản là lúc thèm.",
      ],
    },
  ],
};

export const PACKAGING_ITEMS = [
  {
    id: "size-l",
    code: "Size L",
    title: "Hộp Bánh Kem Lớn (Big Cakes 12–16cm)",
    subtitle: "Thiết Kế Ngôi Nhà Mái Hồng & Sọc Xanh Pastel",
    imageSrc: "/assets/packaging/packaging-size-l.png?v=31",
    highlights: [
      "Mặt ngoài nổi bật với sọc trắng xanh tươi sáng, mái nhà hồng đặc trưng cùng ô cửa sổ ngôi sao và vòm mái đáng yêu.",
      "Mặt trong phủ hồng pastel chấm bi xanh, minh họa kệ bánh và chiếc đồng hồ ngôi sao ngọt ngào.",
      "In khẩu hiệu 'Make a wish. Take a bite' và tem niêm phong chỉn chu từ tiệm bánh WISH.",
    ],
  },
  {
    id: "size-m",
    code: "Size M",
    title: "Hộp Quà Pastry & Combo (Croissant / Roll / Tart)",
    subtitle: "Hộp Sọc Ngang Viền Ren Trắng & Nốt Nhạc Sao",
    imageSrc: "/assets/packaging/packaging-size-m.png?v=31",
    highlights: [
      "Nắp gập hồng rực rỡ kết hợp sọc ngang xanh mát và đường viền ren trắng đồng bộ thẩm mỹ tiệm WISH.",
      "Họa tiết khóa nhạc và những ngôi sao 5 cánh vui mắt chạy dọc thân hộp.",
      "Lớp lót bên trong cứng cáp giúp bảo vệ trọn vẹn lớp sốt và glazing của Croissant cùng Cinnamon Roll.",
    ],
  },
  {
    id: "size-s-xs",
    code: "Size S & XS",
    title: "Hộp Bánh Mini 10cm (S) & Túi Xách Quà Tặng (XS)",
    subtitle: "Hộp Khay Vàng Chanh Tươi & Túi Cửa Sổ Trái Tim",
    imageSrc: "/assets/packaging/packaging-size-s-xs.png?v=31",
    highlights: [
      "Size S: Khay đáy vàng chanh rực rỡ kết hợp viền ren hồng-trắng và ô cửa sổ vòm nhà giữ form bánh 10cm.",
      "Size XS: Túi xách đứng sắc xanh tươi sáng, mái tam giác hồng và ô cửa sổ trái tim có cánh xinh xắn.",
      "Đi kèm thông điệp nhỏ: 'Made with sugar, spice and love' từ cửa hàng Phan Huy Ích, Gò Vấp.",
    ],
  },
];
