export type ProductCategory = "cakes" | "baked-goods" | "combo";
export type MenuShelfId = "cakes-big" | "cakes-small" | "combo" | "baked-goods";

export interface ProductImage {
  src: string;
  alt: string;
  altEn?: string;
  variantTag?: string;
  variantTagEn?: string;
}

export interface ProductOptionGroup {
  label: string;
  labelEn?: string;
  choices: {
    id: string;
    label: string;
    labelEn?: string;
    priceDelta?: number;
    overridePrice?: number;
    imageSrc?: string;
  }[];
}

export interface WishesProduct {
  id: string;
  lineNumber: string;
  displayName: string; // ASCII for AButterflyOnaDaffodil display font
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
  highlightsEn?: string[];
  notes?: string[];
  notesEn?: string[];
  optionGroups: ProductOptionGroup[];
}

export interface MenuShelfSectionMeta {
  id: MenuShelfId;
  displayTitle: string; // Pure Latin ASCII for AButterflyOnaDaffodil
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

export const MENU_SHELF_SECTIONS: MenuShelfSectionMeta[] = [
  {
    id: "cakes-big",
    displayTitle: "Celebration Cakes",
    titleVi: "BÁNH KEM - BÁNH SINH NHẬT",
    titleEn: "CELEBRATION & BIRTHDAY CAKES",
    subtitleVi: "Bánh kem tạo hình thủ công kích thước ø18cm – ø20cm cho mọi dịp đặc biệt",
    subtitleEn: "Handcrafted ø18cm – ø20cm celebration cakes sculpted for bright gatherings",
  },
  {
    id: "cakes-small",
    displayTitle: "Petite Cakes",
    titleVi: "BÁNH KEM NHỎ",
    titleEn: "PETITE CAKES & SLICES",
    subtitleVi: "Bánh kem mini ø10cm – ø12cm & bánh lát tự thưởng có sẵn mỗi ngày",
    subtitleEn: "Daily ø10cm – ø12cm mini cakes & slices ready to brighten any day",
  },
  {
    id: "combo",
    displayTitle: "Sweet Combos",
    titleVi: "COMBO",
    titleEn: "CURATED GIFT COMBOS",
    subtitleVi: "Bộ đôi ngọt ngào ghép chuẩn từ bộ sưu tập bánh nướng & bánh kem WISH",
    subtitleEn: "Thoughtful pairings curated from WISH’s baked goods & sculpted cakes",
  },
  {
    id: "baked-goods",
    displayTitle: "Daily Bakes",
    titleVi: "BÁNH NƯỚNG",
    titleEn: "FRESH BAKED GOODS",
    subtitleVi: "Cinnamon Roll, Tart & Wishes Cookie nướng mới thơm lừng mỗi sáng",
    subtitleEn: "Cinnamon Roll, Artisan Tart & Wishes Cookie baked fresh every morning",
  },
];

// Core reference baked items built directly from WISH Catalogue (BÁNH NƯỚNG)
export const WISHES_PRODUCTS: WishesProduct[] = [
  {
    id: "cinnamon-roll",
    lineNumber: "01",
    displayName: "Cinnamon Roll",
    viName: "Cinnamon Roll (Bánh Cuộn Quế)",
    cardTitle: "Cinnamon Roll (Bánh Cuộn Quế)",
    cardTitleEn: "Cinnamon Roll",
    category: "baked-goods",
    shelfId: "baked-goods",
    statusTag: "NEW IN",
    badgeText: "45.000đ",
    priceRangeLabel: "45.000 VNĐ",
    basePrice: 45000,
    imageSrc: "/assets/catalogue/cinnamon-roll.jpg",
    images: [
      {
        src: "/assets/catalogue/cinnamon-roll.jpg",
        alt: "Cinnamon Roll phủ men kem Vani và cốm sao pastel tại WISH",
        altEn: "Handcrafted Cinnamon Roll with vanilla glaze and pastel star sprinkles",
        variantTag: "Cinnamon Roll",
        variantTagEn: "Cinnamon Roll",
      },
    ],
    shortDesc: "Cuộn quế thơm nồng bơ đường, dùng ấm cùng lớp icing Vani hoặc Sô-cô-la & cốm sao pastel.",
    fullDesc:
      "Bánh cuộn quế dạng tròn làm từ bột lên men nở, phết hỗn hợp quế, đường và bơ rồi cuộn tròn nướng vàng. Phủ lớp kem đường (icing) Vani hoặc Sô-cô-la cùng cốm ngôi sao pastel đặc trưng nhà WISH.",
    fullDescEn:
      "Warm, pillowy laminated cinnamon roll swirled with brown sugar, aromatic cinnamon, and butter—finished with silky Vanilla or Chocolate glaze and signature pastel star sprinkles.",
    highlights: [
      "Hương quế ấm áp quyện bơ đường thơm lừng, cốt bánh mềm dai tự nhiên",
      "Lựa chọn lớp icing mịn màng: Kem Vani hoặc Sô-cô-la",
      "Đồng giá 45.000 VNĐ mỗi phần nướng mới trong ngày",
    ],
    highlightsEn: [
      "Warm aromatic cinnamon & brown-butter layers baked fresh each morning",
      "Choice of silky Vanilla or dark Chocolate icing glaze with star confetti",
      "Fixed 45,000 VND per individual warm baked roll",
    ],
    notes: [
      "Ngon nhất khi thưởng thức ấm; có thể quay nhẹ 15 giây trước khi dùng để lớp icing tan mềm.",
    ],
    notesEn: [
      "Best enjoyed warm; gently warm for 15 seconds to awaken the butter-cinnamon glaze.",
    ],
    optionGroups: [
      {
        label: "Lớp kem phủ (Glaze)",
        labelEn: "Icing Glaze",
        choices: [
          { id: "vanilla", label: "Kem Vani Cốm Sao Pastel", labelEn: "Vanilla Pastel Star Glaze" },
          { id: "chocolate", label: "Kem Sô-cô-la Bóng", labelEn: "Chocolate Cocoa Glaze" },
        ],
      },
    ],
  },
  {
    id: "tart",
    lineNumber: "02",
    displayName: "Tart",
    viName: "Tart (Bánh Tart Thủ Công)",
    cardTitle: "Tart (Bánh Tart Thủ Công)",
    cardTitleEn: "Tart",
    category: "baked-goods",
    shelfId: "baked-goods",
    statusTag: "SIGNATURE",
    badgeText: "35.000đ",
    priceRangeLabel: "35.000 – 95.000 VNĐ",
    basePrice: 35000,
    imageSrc: "/assets/catalogue/tart.jpg",
    images: [
      {
        src: "/assets/catalogue/tart.jpg",
        alt: "Bộ ba bánh Tart thủ công vị Kem Vani Gấu Xanh, Sô-cô-la & Matcha Gấu Ngủ",
        altEn: "Trio of handcrafted WISH Tarts with vanilla bear, cocoa cream, and matcha bear toppers",
        variantTag: "Bộ 3 Vị Tart WISH",
        variantTagEn: "Trio Tart Lineup",
      },
    ],
    shortDesc: "Vỏ tart giòn thơm bơ Pháp ôm trọn nhân kem Vani, Sô-cô-la hoặc Matcha đính gấu sô-cô-la.",
    fullDesc:
      "Đế tart thủ công giòn rụm hòa quyện cùng lớp kem trứng custard mịn tan, phủ topping Gấu Ngủ pastel, Sô-cô-la đen xoáy kem tươi và cốm sao lấp lánh. Chọn 1 chiếc lẻ hoặc hộp 3 chiếc mix đủ vị.",
    fullDescEn:
      "Crisp golden pastry tart shells filled with velvety custard cream and topped with pastel sculpted bears, cocoa ganache peaks, and WISH confetti stars. Order single tarts or a 3-piece assorted tasting box.",
    highlights: [
      "Đế bánh tart nướng vàng giòn xốp, giữ độ giòn nhiều giờ",
      "3 phiên bản topping đặc trưng: Kem Vani Sao Pastel / Sô-cô-la Kem Tươi / Matcha Gấu Ngủ",
      "Tiện lợi đặt lẻ 1 chiếc (35.000đ) hoặc Hộp 3 chiếc mix đủ 3 vị (95.000đ)",
    ],
    highlightsEn: [
      "Crisp hand-pressed French butter pastry shells baked to golden lightness",
      "3 playful signature toppings: Vanilla Star Bear, Dark Choco Swirl, & Matcha Sleeping Bear",
      "Available individually (35,000 VND) or as a 3-piece Assorted Gift Trio (95,000 VND)",
    ],
    notes: [
      "Giữ lạnh nhẹ trước khi ăn để nhân kem custard và gấu sô-cô-la giữ trọn hình dáng.",
    ],
    notesEn: [
      "Keep mildly chilled until serving to preserve crisp shell structure and sculpted bear toppers.",
    ],
    optionGroups: [
      {
        label: "Quy cách đóng hộp (Pack)",
        labelEn: "Pack Size",
        choices: [
          {
            id: "single",
            label: "1 Chiếc Lẻ — 35.000đ",
            labelEn: "Single Tart (1 pc) — 35,000 VND",
            overridePrice: 35000,
          },
          {
            id: "trio-box",
            label: "Hộp 3 Chiếc Mix Đủ Vị — 95.000đ",
            labelEn: "Assorted Trio Box (3 pcs) — 95,000 VND",
            overridePrice: 95000,
          },
        ],
      },
      {
        label: "Hương vị ưu tiên (Flavor)",
        labelEn: "Preferred Flavor",
        choices: [
          { id: "vanilla-bear", label: "Kem Vani Gấu Xanh & Sao", labelEn: "Vanilla Pastel Bear & Stars" },
          { id: "choco-swirl", label: "Sô-cô-la Đen & Kem Tươi", labelEn: "Dark Choco & Whipped Peak" },
          { id: "pink-matcha", label: "Kem Dâu Hồng & Gấu Matcha", labelEn: "Strawberry Cream & Matcha Bear" },
        ],
      },
    ],
  },
  {
    id: "wishes-cookie",
    lineNumber: "03",
    displayName: "Wishes Cookie",
    viName: "Wishes Cookie (Bánh Quy Gấu & Sao)",
    cardTitle: "Wishes Cookie (Bánh Quy Gấu & Sao)",
    cardTitleEn: "Wishes Cookie",
    category: "baked-goods",
    shelfId: "baked-goods",
    statusTag: "SIGNATURE",
    badgeText: "45.000đ",
    priceRangeLabel: "45.000 – 220.000 VNĐ",
    basePrice: 45000,
    imageSrc: "/assets/catalogue/wishes-cookie.jpg",
    images: [
      {
        src: "/assets/catalogue/wishes-cookie.jpg",
        alt: "Bộ sưu tập Wishes Cookie tạo hình gấu đắp chăn, sao vàng & sô-cô-la muối biển",
        altEn: "Assorted handcrafted Wishes Cookie lineup: Bear Blanket, Star Swirl & Dark Choco",
        variantTag: "Bộ Sưu Tập Wishes Cookie",
        variantTagEn: "Wishes Cookie Lineup",
      },
    ],
    shortDesc: "Bánh quy bơ thủ công tạo hình Gấu Ngủ Đắp Chăn, Sao Vàng & Sô-cô-la muối biển giòn thơm.",
    fullDesc:
      "Bộ sưu tập Wishes Cookie đặc trưng của tiệm: bánh quy bơ giòn rụm trang trí kẹo đường hoàng gia & nhân vật gấu pastel (Gấu Đắp Chăn Xanh Hồng, Đôi Gấu Song Sinh, Ngôi Sao Tím Vàng, Sô-cô-la Gấu Vàng và Matcha Nốt Nhạc).",
    fullDescEn:
      "WISH's iconic small-batch butter cookies hand-decorated with royal icing bears, blankets, stars, and cocoa nibs—ranging from cozy double-bear biscuit beds to sea-salt dark chocolate rounds.",
    highlights: [
      "Tạo hình đa dạng theo bộ ảnh Catalogue chính thức tại WISH",
      "Nguyên liệu bơ Pháp & sô-cô-la nguyên chất, ít ngọt giữ trọn độ giòn bơ",
      "Tùy chọn mua lẻ 1 chiếc hoặc đóng hộp quà tặng 3 / 6 chiếc",
    ],
    highlightsEn: [
      "All 6 collectible WISH designs straight from our boutique pastry kitchen",
      "Low-sugar French butter dough baked crisp to hold sculpted pastel piping",
      "Choose single treats or curated 3-piece / 6-piece gift assortment boxes",
    ],
    notes: [
      "Bảo quản hộp kín ở nơi thoáng mát; giữ giòn thơm lên đến 7 ngày.",
    ],
    notesEn: [
      "Store airtight in a cool dry spot; stays crisp and buttery for up to 7 days.",
    ],
    optionGroups: [
      {
        label: "Quy cách đặt bánh (Option)",
        labelEn: "Box Option",
        choices: [
          { id: "single", label: "1 Chiếc Lẻ — 45.000đ", labelEn: "Single Cookie (1 pc) — 45,000 VND", overridePrice: 45000 },
          { id: "box-3", label: "Hộp 3 Chiếc Mix — 120.000đ", labelEn: "Assorted Box (3 pcs) — 120,000 VND", overridePrice: 120000 },
          { id: "box-6", label: "Full Set 6 Chiếc Catalogue — 220.000đ", labelEn: "Full Catalogue Box (6 pcs) — 220,000 VND", overridePrice: 220000 },
        ],
      },
      {
        label: "Mẫu yêu thích (Design)",
        labelEn: "Cookie Design",
        choices: [
          { id: "bear-blanket", label: "Gấu Ngủ Đắp Chăn Xanh Hồng", labelEn: "Sleeping Bears Under Mint Blanket" },
          { id: "choco-bear", label: "Sô-cô-la Đen Gấu Vàng", labelEn: "Dark Cocoa Cookie & Yellow Bear" },
          { id: "star-swirl", label: "Gấu Tím Ngôi Sao Vàng", labelEn: "Purple Bear & Yellow Star Swirl" },
          { id: "twin-tile", label: "Đôi Gấu Xanh Vàng Vuông Hồng", labelEn: "Twin Bears Pink Tile" },
          { id: "pink-swirl", label: "Gấu Hồng Kem Xoáy", labelEn: "Pink Bear Cream Swirl" },
        ],
      },
    ],
  },
];

const CINNAMON_ITEM = WISHES_PRODUCTS.find((p) => p.id === "cinnamon-roll")!;
const TART_ITEM = WISHES_PRODUCTS.find((p) => p.id === "tart")!;
const COOKIE_ITEM = WISHES_PRODUCTS.find((p) => p.id === "wishes-cookie")!;

export const STOREFRONT_MENU_ITEMS: WishesProduct[] = [
  // ── 1. BÁNH KEM - BÁNH SINH NHẬT (Exact 3 Catalogue files -> lg:grid-cols-3) ──
  {
    id: "melon-cheesecake-18cm",
    lineNumber: "01",
    displayName: "Melon Cheesecake",
    viName: "Melon Cheesecake (Dưa Lưới Kem Phô Mai)",
    cardTitle: "Melon Cheesecake (Dưa Lưới) | ø18cm",
    cardTitleEn: "Melon Cheesecake | ø18cm",
    category: "cakes",
    shelfId: "cakes-big",
    statusTag: "NEW IN",
    badgeText: "420.000đ",
    priceRangeLabel: "420.000 – 480.000 VNĐ",
    basePrice: 420000,
    imageSrc: "/assets/catalogue/melon-cheesecake-18cm.jpg",
    images: [
      {
        src: "/assets/catalogue/melon-cheesecake-18cm.jpg",
        alt: "Bánh sinh nhật Melon Cheesecake dưa lưới kem phô mai ø18cm tại WISH",
        altEn: "Melon Cheesecake ø18cm celebration cake with pastel mint airbrush and cherry crown",
        variantTag: "Melon Cheesecake ø18cm",
        variantTagEn: "Melon Cheesecake ø18cm",
      },
    ],
    shortDesc: "Bánh sinh nhật dưa lưới & kem phô mai tạo hình chú gấu xanh bạc hà điểm cherry đỏ mọng.",
    fullDesc:
      "Tác phẩm sinh nhật nổi bật với lớp kem phô mai thanh mát hương dưa lưới Nhật, phủ airbrush xanh ngọc chuyển sắc, trang trí viền sò tím pastel, cốm ngôi sao vàng hồng và quả cherry đỏ tươi trên đỉnh bánh ø18cm.",
    fullDescEn:
      "Lush ø18cm celebration cheesecake infused with ripe cantaloupe melon cream—hand-sculpted in pastel mint airbrush shading with purple scalloped trim, star sprinkles, and a ruby cherry topper.",
    highlights: [
      "Kích thước tiệc sinh nhật ø18cm (hoặc nâng cấp ø20cm)",
      "Hương vị Signature Melon Cheesecake thanh mát, ít ngấy",
      "Đóng hộp WISH Size L kèm bộ thìa ngôi sao & thiệp chúc",
    ],
    highlightsEn: [
      "Party-ready ø18cm silhouette (upgradeable to ø20cm)",
      "Refreshing cantaloupe-infused cream cheese mousse balanced with light sponge",
      "Delivered in WISH House Box Size L with star spoons & candles",
    ],
    notes: [
      "Giữ bánh ở nhiệt độ 2°C – 6°C và dùng ngon nhất trong vòng 48 giờ kể từ khi giao.",
    ],
    notesEn: [
      "Keep refrigerated at 2°C – 6°C; best savored within 48 hours of delivery.",
    ],
    optionGroups: [
      {
        label: "Kích thước (Size)",
        labelEn: "Cake Size",
        choices: [
          { id: "18cm", label: "ø18cm — 420.000đ", labelEn: "ø18cm — 420,000 VND", overridePrice: 420000 },
          { id: "20cm", label: "ø20cm — 480.000đ", labelEn: "ø20cm — 480,000 VND", overridePrice: 480000 },
        ],
      },
      {
        label: "Ghi chú cốt vị (Flavor)",
        labelEn: "Flavor Profile",
        choices: [
          { id: "melon-cheese", label: "Signature: Melon Cheesecake (Dưa lưới)", labelEn: "Signature: Melon Cheesecake" },
          { id: "classic-cheese", label: "Vanilla Cream Cheesecake", labelEn: "Vanilla Cream Cheesecake" },
        ],
      },
    ],
  },
  {
    id: "signature-banoffee-20cm",
    lineNumber: "02",
    displayName: "Signature Banoffee",
    viName: "Signature Banoffee (Chuối Caramen)",
    cardTitle: "Signature Banoffee (Chuối Caramen) | ø20cm",
    cardTitleEn: "Signature Banoffee | ø20cm",
    category: "cakes",
    shelfId: "cakes-big",
    statusTag: "SIGNATURE",
    badgeText: "460.000đ",
    priceRangeLabel: "460.000 VNĐ",
    basePrice: 460000,
    imageSrc: "/assets/catalogue/signature-banoffee-20cm.jpg",
    images: [
      {
        src: "/assets/catalogue/signature-banoffee-20cm.jpg",
        alt: "Bánh kem sinh nhật Signature Banoffee mặt gấu cầu vồng ngôi sao ø20cm",
        altEn: "Signature Banoffee ø20cm front bear face with rainbow pastel ears & stars",
        variantTag: "Góc Chính Diện",
        variantTagEn: "Front Bear Face",
      },
      {
        src: "/assets/catalogue/signature-banoffee-20cm-ribbon.jpg",
        alt: "Mặt sau Signature Banoffee với nơ ruy-băng lụa xanh bạc hà",
        altEn: "Signature Banoffee ø20cm reverse view with silky mint-teal bow",
        variantTag: "Góc Nơ Ruy-Băng",
        variantTagEn: "Back Mint Ribbon",
      },
    ],
    shortDesc: "Siêu phẩm ø20cm hương vị Banoffee chuối caramel đặc trưng với đôi tai cầu vồng pastel rực rỡ.",
    fullDesc:
      "Chiếc bánh sinh nhật kích thước lớn ø20cm kết hợp lớp kem bơ trắng mịn màng, nhân chuối chín caramel và sốt kem béo dịu, tạo hình mặt gấu đáng yêu cùng đôi tai bông cầu vồng xoáy cốm xanh lime và nơ ruy-băng xanh ngọc ở mặt sau.",
    fullDescEn:
      "Showstopping ø20cm Signature Banoffee cake layering roasted banana caramel and whipped mascarpone cream inside a white rainbow-eared bear dome adorned with airbrushed stars and a mint ribbon behind.",
    highlights: [
      "Kích thước lớn ø20cm phù hợp bữa tiệc 8–12 người",
      "Vị Signature Banoffee: chuối chín, caramel bơ mặn & kem tươi thanh dịu",
      "Nhấp vào ảnh phụ để xem cả hai góc tạo hình mặt gấu & nơ ruy-băng",
    ],
    highlightsEn: [
      "Generous ø20cm centerpiece ideal for 8–12 celebration guests",
      "House-made salted caramel, caramelized banana, & light whipped cream layers",
      "Check both front sculpted face & rear mint satin ribbon views in the gallery",
    ],
    notes: [
      "Bảo quản lạnh 2°C – 6°C; tháo ruy-băng trang trí trước khi cắt bánh.",
    ],
    notesEn: [
      "Keep chilled at 2°C – 6°C; remove decorative satin ribbon before slicing.",
    ],
    optionGroups: [
      {
        label: "Kích thước (Size)",
        labelEn: "Cake Size",
        choices: [
          { id: "20cm", label: "ø20cm — 460.000đ", labelEn: "ø20cm — 460,000 VND", overridePrice: 460000 },
          { id: "18cm", label: "ø18cm — 410.000đ", labelEn: "ø18cm — 410,000 VND", overridePrice: 410000 },
        ],
      },
      {
        label: "Phong cách trang trí (Finish)",
        labelEn: "Finish Style",
        choices: [
          { id: "front-face", label: "Gấu Mặt Cười & Tai Cầu Vồng", labelEn: "Classic Bear Face & Pastel Ears" },
          { id: "extra-stars", label: "Thêm Viền Sao Pastel", labelEn: "Extra Pastel Star Borders" },
        ],
      },
    ],
  },
  {
    id: "signature-banoffee-20cm-ribbon",
    lineNumber: "03",
    displayName: "Signature Banoffee Ribbon",
    viName: "Signature Banoffee Nơ Xanh | ø20cm",
    cardTitle: "Signature Banoffee Nơ Xanh | ø20cm",
    cardTitleEn: "Signature Banoffee Ribbon | ø20cm",
    category: "cakes",
    shelfId: "cakes-big",
    statusTag: "NEW IN",
    badgeText: "480.000đ",
    priceRangeLabel: "480.000 VNĐ",
    basePrice: 480000,
    imageSrc: "/assets/catalogue/signature-banoffee-20cm-ribbon.jpg",
    images: [
      {
        src: "/assets/catalogue/signature-banoffee-20cm-ribbon.jpg",
        alt: "Bánh kem Signature Banoffee phiên bản thắt nơ ruy-băng lụa xanh pastel ø20cm",
        altEn: "Signature Banoffee Ribbon Edition ø20cm featuring large mint satin bow",
        variantTag: "Nơ Lụa Xanh Mint",
        variantTagEn: "Mint Satin Ribbon",
      },
      {
        src: "/assets/catalogue/signature-banoffee-20cm.jpg",
        alt: "Góc mặt trước đôi tai cầu vồng của Signature Banoffee ø20cm",
        altEn: "Front sculpted face view of Signature Banoffee ø20cm",
        variantTag: "Mặt Trước Bánh",
        variantTagEn: "Front Face Angle",
      },
    ],
    shortDesc: "Phiên bản tiệc ø20cm thắt nơ lụa xanh bạc hà bản lớn sang trọng cùng đôi tai kem cầu vồng.",
    fullDesc:
      "Phiên bản trang trí nơ ruy-băng lụa xanh mint nổi bật ôm trọn thân bánh ø20cm cùng nhân Banoffee chuối caramel đặc sản nhà WISH. Lựa chọn hoàn hảo cho những bữa tiệc sinh nhật, kỷ niệm yêu thích vẻ đẹp balletcore ngọt ngào.",
    fullDescEn:
      "Coquette-inspired presentation of our Signature Banoffee ø20cm tied with an oversized luminous mint silk bow over hand-painted rainbow stars and buttercream pom-pom ears.",
    highlights: [
      "Kích thước chuẩn ø20cm kết hợp nơ ruy-băng lụa xanh pastel thủ công",
      "Nhân Signature Banoffee: chuối chín tươi, caramel mặn & kem whipping",
      "Tặng kèm thiệp WISH, nến sinh nhật & bộ thìa ngôi sao",
    ],
    highlightsEn: [
      "Full ø20cm Signature Banoffee finished with an artisan mint satin bow",
      "Rich banana-toffee core layered with light vanilla whipped frosting",
      "Complimentary pastel candles & star celebration spoons included",
    ],
    notes: [
      "Bảo quản ngăn mát tủ lạnh ngay khi nhận bánh; dùng ngon trong 48 giờ.",
    ],
    notesEn: [
      "Refrigerate immediately upon delivery and enjoy within 48 hours.",
    ],
    optionGroups: [
      {
        label: "Kích thước (Size)",
        labelEn: "Cake Size",
        choices: [
          { id: "20cm", label: "ø20cm Ribbon — 480.000đ", labelEn: "ø20cm Ribbon — 480,000 VND", overridePrice: 480000 },
          { id: "18cm", label: "ø18cm Ribbon — 430.000đ", labelEn: "ø18cm Ribbon — 430,000 VND", overridePrice: 430000 },
        ],
      },
      {
        label: "Màu nơ ruy-băng (Ribbon)",
        labelEn: "Ribbon Color",
        choices: [
          { id: "mint-cyan", label: "Xanh Mint Pastel (Như ảnh)", labelEn: "Mint Pastel Silk (Shown)" },
          { id: "hot-pink", label: "Hồng Ribbon WISH", labelEn: "WISH Hot Pink Satin" },
        ],
      },
    ],
  },

  // ── 2. BÁNH KEM NHỎ (Exact 4 Catalogue files -> lg:grid-cols-4) ──
  {
    id: "banoffee-tux-cat-10cm",
    lineNumber: "04",
    displayName: "Banoffee Tux Cat",
    viName: "Banoffee Tux Cat (Mèo Đen) | ø10cm",
    cardTitle: "Banoffee Tux Cat (Mèo Đen) | ø10cm",
    cardTitleEn: "Banoffee Tux Cat | ø10cm",
    category: "cakes",
    shelfId: "cakes-small",
    statusTag: "SIGNATURE",
    badgeText: "115.000đ",
    priceRangeLabel: "115.000 VNĐ",
    basePrice: 115000,
    imageSrc: "/assets/catalogue/banoffee-tux-cat-10cm.jpg",
    images: [
      {
        src: "/assets/catalogue/banoffee-tux-cat-10cm.jpg",
        alt: "Bánh kem nhỏ ø10cm Banoffee Tux Cat mèo đen tai xoắn hồng & sao vàng",
        altEn: "Banoffee Tux Cat ø10cm black cocoa cat cake with pink swirl ears and yellow star horns",
        variantTag: "Banoffee Tux Cat ø10cm",
        variantTagEn: "Banoffee Tux Cat ø10cm",
      },
    ],
    shortDesc: "Mèo đen Tuxedo ø10cm với đôi tai xoắn hồng Y2K, viền ngôi sao vàng & nhân Banoffee chuối caramel.",
    fullDesc:
      "Chiếc bánh kem mini kích thước ø10cm hình chú mèo Tuxedo đen huyền bí, điểm nhấn tai xoắn kem hồng rực rỡ, hai ngôi sao sô-cô-la vàng chanh và cốt vị Banoffee chuối caramel trứ danh — luôn có sẵn mỗi ngày để bạn tự thưởng.",
    fullDescEn:
      "Our iconic ø10cm Tuxedo Cat cake cloaked in smooth dark cocoa cream with neon pink swirl ears, lemon-yellow star wings, and a luscious banana-caramel Banoffee center.",
    highlights: [
      "Kích thước nhỏ gọn ø10cm (1–2 người ăn) có sẵn hằng ngày tại Gò Vấp",
      "Lớp vỏ cacao đen ít ngọt cân bằng nhân Banoffee chuối caramel béo thơm",
      "Đóng hộp WISH Size S khay vàng chanh kèm thìa ngôi sao",
    ],
    highlightsEn: [
      "Petite ø10cm everyday cake crafted fresh each morning for 1–2 servings",
      "Bittersweet cocoa cream shell balancing sweet banana-toffee inside",
      "Packed in our signature WISH lemon-yellow Size S house box",
    ],
    optionGroups: [
      {
        label: "Kích thước (Size)",
        labelEn: "Size",
        choices: [
          { id: "10cm", label: "ø10cm (Available Daily) — 115.000đ", labelEn: "ø10cm Daily — 115,000 VND", overridePrice: 115000 },
          { id: "12cm", label: "Nâng cấp ø12cm — 185.000đ", labelEn: "Upgrade ø12cm — 185,000 VND", overridePrice: 185000 },
        ],
      },
      {
        label: "Cốt bánh kèm (Center)",
        labelEn: "Core Flavor",
        choices: [
          { id: "banoffee", label: "Signature Banoffee (Chuối Caramel)", labelEn: "Signature Banoffee" },
          { id: "choco-banoffee", label: "Extra Dark Cocoa Banoffee", labelEn: "Extra Dark Cocoa Banoffee" },
        ],
      },
    ],
  },
  {
    id: "mewi-cheesecake-12cm",
    lineNumber: "05",
    displayName: "Mewi Cheesecake",
    viName: "Mewi Cheesecake (Mèo Trắng) | ø12cm",
    cardTitle: "Mewi Cheesecake (Mèo Trắng) | ø12cm",
    cardTitleEn: "Mewi Cheesecake | ø12cm",
    category: "cakes",
    shelfId: "cakes-small",
    statusTag: "NEW IN",
    badgeText: "240.000đ",
    priceRangeLabel: "240.000 VNĐ",
    basePrice: 240000,
    imageSrc: "/assets/catalogue/mewi-cheesecake-12cm.jpg",
    images: [
      {
        src: "/assets/catalogue/mewi-cheesecake-12cm.jpg",
        alt: "Bánh kem ø12cm Mewi Cheesecake mèo trắng nơ hồng, nến hồng và viền sao xanh",
        altEn: "Mewi Cheesecake ø12cm white sculpted cat dome with twin pink ear bows, candles & blue stars",
        variantTag: "Mewi Cheesecake ø12cm",
        variantTagEn: "Mewi Cheesecake ø12cm",
      },
    ],
    shortDesc: "Mèo trắng Mewi ø12cm thắt nơ ruy-băng hồng, điểm mắt sao & hai cây nến điều ước sẵn sàng thổi nến.",
    fullDesc:
      "Mewi Cheesecake kích thước ø12cm là chiếc bánh tạo hình mèo trắng tinh khôi đội cặp nơ ruy-băng hồng trên tai, mắt sao hồng lấp lánh cùng hai ngọn nến hồng đặt bên viền sò kem xanh dương — bên trong là cốt Cheesecake kem phô mai mềm mịn.",
    fullDescEn:
      "Charming ø12cm sculpted Mewi white cat cheesecake wearing delicate pink ribbon ear bows, starry pink eyes, twin pink wish candles, and sky-blue scalloped cream piping.",
    highlights: [
      "Kích thước ø12cm lý tưởng cho buổi tiệc nhỏ 2–4 người",
      "Kèm sẵn 2 ngọn nến hồng nghệ thuật & nơ ruy-băng trên bánh",
      "Cốt Cheesecake phô mai tươi mượt mịn, vị ngọt dịu nhẹ",
    ],
    highlightsEn: [
      "Petite celebration ø12cm size perfect for 2–4 people",
      "Includes sculpted pink ribbon ear accents & dual pink candles",
      "Silky vanilla cream cheese mousse base with light delicate sweetness",
    ],
    optionGroups: [
      {
        label: "Kích thước (Size)",
        labelEn: "Cake Size",
        choices: [
          { id: "12cm", label: "ø12cm — 240.000đ", labelEn: "ø12cm — 240,000 VND", overridePrice: 240000 },
          { id: "10cm", label: "ø10cm Mini — 175.000đ", labelEn: "ø10cm Mini — 175,000 VND", overridePrice: 175000 },
        ],
      },
      {
        label: "Vị Cheesecake (Style)",
        labelEn: "Cheesecake Style",
        choices: [
          { id: "classic-cheese", label: "Cheesecake Vani Cổ Điển", labelEn: "Classic Vanilla Cheesecake" },
          { id: "berry-cheese", label: "Cheesecake Nhân Mứt Dâu", labelEn: "Strawberry Compote Cheesecake" },
        ],
      },
    ],
  },
  {
    id: "banoffee-slice",
    lineNumber: "06",
    displayName: "Banoffee Slice",
    viName: "Banoffee Slice (Bánh Lát)",
    cardTitle: "Banoffee Slice (Bánh Lát)",
    cardTitleEn: "Banoffee Slice",
    category: "cakes",
    shelfId: "cakes-small",
    statusTag: "NEW IN",
    badgeText: "75.000đ",
    priceRangeLabel: "75.000 VNĐ",
    basePrice: 75000,
    imageSrc: "/assets/catalogue/banoffee-slice.jpg",
    images: [
      {
        src: "/assets/catalogue/banoffee-slice.jpg",
        alt: "Banoffee Slice lát bánh hình tai mèo phủ kem trắng, chuối hình sao & cherry đỏ",
        altEn: "Banoffee Slice topped with glazed banana stars, chocolate trim & fresh cherry",
        variantTag: "Banoffee Slice",
        variantTagEn: "Banoffee Slice",
      },
    ],
    shortDesc: "Lát bánh cắt nhỏ từ mèo Banoffee đính lát chuối tạo hình ngôi sao, đế sô-cô-la & cherry đỏ.",
    fullDesc:
      "Phiên bản lát bánh (Slice) nhỏ xinh mang trọn hương vị Banoffee chuối caramel thượng hạng: đế sô-cô-la đen đậm đà, thành bánh điểm 3 lát chuối caramel tạo hình ngôi sao vàng óng và trái cherry đỏ căng mọng trên chóp.",
    fullDescEn:
      "Individual sculpted slice of our Signature Banoffee featuring dark cocoa biscuit trim, caramelized banana cutouts shaped like stars, fluffy cream frosting, and a stemmed cherry topper.",
    highlights: [
      "Khẩu phần tự thưởng 1 người — giá nhẹ nhàng 75.000 VNĐ",
      "Chuối tươi cắt ngôi sao phủ đường khò caramel giòn thơm bên hông lát bánh",
      "Có sẵn hằng ngày tại tủ bánh WISH Gò Vấp",
    ],
    highlightsEn: [
      "Solo treat portion priced cleanly at 75,000 VND",
      "Hand-cut star-shaped caramelized banana slices inlaid along the frosting",
      "Available every day for quick grab-and-go indulgence",
    ],
    optionGroups: [
      {
        label: "Phần đặt bánh (Portion)",
        labelEn: "Portion",
        choices: [
          { id: "slice-1", label: "1 Lát Banoffee Slice — 75.000đ", labelEn: "1 Banoffee Slice — 75,000 VND", overridePrice: 75000 },
          { id: "slice-2", label: "Cặp 2 Lát (Tiết kiệm) — 140.000đ", labelEn: "Pair of 2 Slices — 140,000 VND", overridePrice: 140000 },
        ],
      },
    ],
  },
  {
    id: "cheesecake-slice",
    lineNumber: "07",
    displayName: "Cheesecake Slice",
    viName: "Cheesecake Slice (Bánh Lát)",
    cardTitle: "Cheesecake Slice (Bánh Lát)",
    cardTitleEn: "Cheesecake Slice",
    category: "cakes",
    shelfId: "cakes-small",
    statusTag: "SIGNATURE",
    badgeText: "75.000đ",
    priceRangeLabel: "75.000 VNĐ",
    basePrice: 75000,
    imageSrc: "/assets/catalogue/cheesecake-slice.jpg",
    images: [
      {
        src: "/assets/catalogue/cheesecake-slice.jpg",
        alt: "Cheesecake Slice trụ trắng nhỏ xinh trang trí 4 trái cherry & cốm sao bạc hà",
        altEn: "Tall petite Cheesecake Slice crowned with four glossy cherries and mint star confetti",
        variantTag: "Cheesecake Slice",
        variantTagEn: "Cheesecake Slice",
      },
    ],
    shortDesc: "Bánh kem phô mai trụ nhỏ phủ kem trắng mịn, 4 trái cherry đỏ tươi, viền bơ vàng & cốm sao xanh.",
    fullDesc:
      "Chiếc bánh Cheesecake cỡ cá nhân tạo hình trụ tròn đáng yêu với đường viền sò kem vàng bơ, 4 quả cherry tươi căng mọng trên mặt bánh cùng chi tiết sao bạc hà pastel — lựa chọn chuẩn vị cho buổi chiều muốn một miếng bánh kem nhẹ bụng.",
    fullDescEn:
      "Charming personal cylinder cheesecake frosted in whipped cream cheese, trimmed with pastel butter-yellow scallops, mint stars, and four plump stemmed cherries.",
    highlights: [
      "Khẩu phần vừa vặn 75.000 VNĐ — không cần chờ dịp đặc biệt",
      "4 trái cherry tươi kết hợp nhân Cheesecake phô mai mềm ẩm",
      "Đóng hộp riêng sạch sẽ, giữ form nguyên vẹn khi giao",
    ],
    highlightsEn: [
      "Just-right 75,000 VND everyday cake portion",
      "Topped with 4 real fresh cherries over velvety cream cheese sponge",
      "Individually boxed to safeguard every delicate piped scallop",
    ],
    optionGroups: [
      {
        label: "Phần đặt bánh (Portion)",
        labelEn: "Portion",
        choices: [
          { id: "slice-1", label: "1 Bánh Cheesecake Slice — 75.000đ", labelEn: "1 Cheesecake Slice — 75,000 VND", overridePrice: 75000 },
          { id: "slice-2", label: "Combo 2 Slice (Banoffee + Cheese) — 140.000đ", labelEn: "Duo Slices (Banoffee + Cheese) — 140,000 VND", overridePrice: 140000 },
        ],
      },
    ],
  },

  // ── 3. COMBO — Strict curated combinations from real Catalogue items (4 cards -> lg:grid-cols-4) ──
  {
    id: "combo-tra-chieu",
    lineNumber: "C-01",
    displayName: "Afternoon Tea Combo",
    viName: "Combo Trà Chiều (Cinnamon Roll + Tart)",
    cardTitle: "Combo Trà Chiều (Cinnamon Roll + Tart)",
    cardTitleEn: "Afternoon Tea Combo (Roll + Tart)",
    category: "combo",
    shelfId: "combo",
    statusTag: "NEW IN",
    comboPairImages: [
      "/assets/catalogue/cinnamon-roll.jpg",
      "/assets/catalogue/tart.jpg",
    ],
    badgeText: "72.000đ",
    priceRangeLabel: "72.000 VNĐ",
    basePrice: 72000,
    imageSrc: "/assets/catalogue/cinnamon-roll.jpg",
    images: [
      {
        src: "/assets/catalogue/cinnamon-roll.jpg",
        alt: "Cinnamon Roll trong Combo Trà Chiều WISH",
        altEn: "Glazed Cinnamon Roll included in Afternoon Tea Combo",
        variantTag: "01 Cinnamon Roll",
        variantTagEn: "01 Cinnamon Roll",
      },
      {
        src: "/assets/catalogue/tart.jpg",
        alt: "Tart thủ công trong Combo Trà Chiều WISH",
        altEn: "Artisan Tart included in Afternoon Tea Combo",
        variantTag: "01 Tart",
        variantTagEn: "01 Artisan Tart",
      },
    ],
    shortDesc: "01 Cinnamon Roll ấm mềm + 01 Tart thủ công tùy chọn vị — tiết kiệm cho buổi trà chiều.",
    fullDesc:
      "Bộ đôi bánh nướng kinh điển từ WISH Bakery: 01 Cinnamon Roll quế bơ thơm nồng phủ icing mịn màng kết hợp cùng 01 bánh Tart kem trứng giòn xốp (chọn 1 trong 3 vị đặc trưng).",
    fullDescEn:
      "Classic morning & tea pairing from WISH: one freshly baked frosted Cinnamon Roll served alongside one crisp Artisan Tart of your choice in a WISH Size M pastry box.",
    highlights: [
      "Gồm: 01 Cinnamon Roll (45k) + 01 Tart Thủ Công (35k) — tiết kiệm chỉ còn 72.000đ",
      "Đóng hộp WISH Size M sọc hồng xanh giữ ấm giòn bánh",
    ],
    highlightsEn: [
      "Includes 01 Cinnamon Roll (45k) + 01 Artisan Tart (35k) bundled for 72,000 VND",
      "Neatly packed inside our striped WISH Size M pastry box",
    ],
    optionGroups: [
      {
        label: "Lớp kem Cinnamon Roll",
        labelEn: "Cinnamon Roll Glaze",
        choices: CINNAMON_ITEM.optionGroups[0].choices,
      },
      {
        label: "Hương vị Tart chọn kèm",
        labelEn: "Tart Flavor",
        choices: TART_ITEM.optionGroups[1].choices,
      },
    ],
  },
  {
    id: "combo-gau-que",
    lineNumber: "C-02",
    displayName: "Cookie & Roll Combo",
    viName: "Combo Gấu & Quế Ngọt (Wishes Cookie + Cinnamon Roll)",
    cardTitle: "Combo Gấu & Quế Ngọt (Cookie + Roll)",
    cardTitleEn: "Bear Cookie & Cinnamon Roll Combo",
    category: "combo",
    shelfId: "combo",
    statusTag: "SIGNATURE",
    comboPairImages: [
      "/assets/catalogue/wishes-cookie.jpg",
      "/assets/catalogue/cinnamon-roll.jpg",
    ],
    badgeText: "82.000đ",
    priceRangeLabel: "82.000 VNĐ",
    basePrice: 82000,
    imageSrc: "/assets/catalogue/wishes-cookie.jpg",
    images: [
      {
        src: "/assets/catalogue/wishes-cookie.jpg",
        alt: "Wishes Cookie tạo hình gấu & sao trong Combo",
        altEn: "Hand-decorated Wishes Cookie in Bear & Roll Combo",
        variantTag: "01 Wishes Cookie",
        variantTagEn: "01 Wishes Cookie",
      },
      {
        src: "/assets/catalogue/cinnamon-roll.jpg",
        alt: "Cinnamon Roll nướng mới cốm sao pastel",
        altEn: "Fresh Cinnamon Roll with pastel confetti stars",
        variantTag: "01 Cinnamon Roll",
        variantTagEn: "01 Cinnamon Roll",
      },
    ],
    shortDesc: "01 Wishes Cookie tạo hình gấu dễ thương + 01 Cinnamon Roll cốm sao ấm nóng.",
    fullDesc:
      "Món quà nhỏ hoàn hảo để làm ngọt ngày làm việc hoặc gửi tặng bạn thân: một chiếc Wishes Cookie bơ giòn tạo hình gấu đi kèm một chiếc Cinnamon Roll phủ kem đường ấm áp.",
    fullDescEn:
      "A joyful duo pairing one sculptural butter Wishes Cookie with one warm pastel-glazed Cinnamon Roll—ready for afternoon coffee breaks or sweet gifting.",
    highlights: [
      "Gồm: 01 Wishes Cookie tự chọn mẫu + 01 Cinnamon Roll",
      "Tiết kiệm hơn mua lẻ — kèm túi giấy hồng xanh WISH",
    ],
    highlightsEn: [
      "Includes 01 Collectible Wishes Cookie + 01 Fresh Cinnamon Roll",
      "Bundled savings presented in WISH signature gift sleeve",
    ],
    optionGroups: [
      {
        label: "Mẫu Wishes Cookie chọn kèm",
        labelEn: "Cookie Design",
        choices: COOKIE_ITEM.optionGroups[1].choices,
      },
      {
        label: "Kem phủ Cinnamon Roll",
        labelEn: "Cinnamon Glaze",
        choices: CINNAMON_ITEM.optionGroups[0].choices,
      },
    ],
  },
  {
    id: "combo-tu-thuong",
    lineNumber: "C-03",
    displayName: "Self-Reward Tux Combo",
    viName: "Combo Tự Thưởng (Banoffee Tux Cat + Tart)",
    cardTitle: "Combo Tự Thưởng (Banoffee Tux Cat + Tart)",
    cardTitleEn: "Self-Reward Combo (Tux Cat + Tart)",
    category: "combo",
    shelfId: "combo",
    statusTag: "SIGNATURE",
    comboPairImages: [
      "/assets/catalogue/banoffee-tux-cat-10cm.jpg",
      "/assets/catalogue/tart.jpg",
    ],
    badgeText: "139.000đ",
    priceRangeLabel: "139.000 VNĐ",
    basePrice: 139000,
    imageSrc: "/assets/catalogue/banoffee-tux-cat-10cm.jpg",
    images: [
      {
        src: "/assets/catalogue/banoffee-tux-cat-10cm.jpg",
        alt: "Bánh kem nhỏ ø10cm Banoffee Tux Cat",
        altEn: "Banoffee Tux Cat ø10cm petite cake",
        variantTag: "01 Banoffee Tux Cat ø10cm",
        variantTagEn: "01 Banoffee Tux Cat ø10cm",
      },
      {
        src: "/assets/catalogue/tart.jpg",
        alt: "Tart kem trứng thủ công WISH",
        altEn: "Handcrafted WISH Tart",
        variantTag: "01 Tart",
        variantTagEn: "01 Tart",
      },
    ],
    shortDesc: "01 Bánh Kem Banoffee Tux Cat ø10cm + 01 Tart giòn thơm — gói trọn phần thưởng sau giờ làm.",
    fullDesc:
      "Set bánh tự thưởng được yêu thích nhất tại WISH Gò Vấp: sự kết hợp giữa chiếc bánh kem mèo Tuxedo ø10cm đậm vị chuối caramel cùng một chiếc Tart kem tươi thủ công.",
    fullDescEn:
      "WISH Gò Vấp’s bestseller solo celebration bundle: one adorable ø10cm Banoffee Tux Cat cake paired with one crisp Artisan Tart.",
    highlights: [
      "Gồm: 01 Banoffee Tux Cat ø10cm (115k) + 01 Tart (35k) chỉ còn 139.000đ",
      "Kèm đầy đủ hộp Size S khay vàng & thìa ngôi sao",
    ],
    highlightsEn: [
      "Combines 01 Banoffee Tux Cat ø10cm + 01 Artisan Tart for 139,000 VND",
      "Packed securely with yellow house box & signature star spoon",
    ],
    optionGroups: [
      {
        label: "Hương vị Tart chọn kèm",
        labelEn: "Tart Flavor",
        choices: TART_ITEM.optionGroups[1].choices,
      },
    ],
  },
  {
    id: "combo-tiec-ngot",
    lineNumber: "C-04",
    displayName: "Mewi Party Combo",
    viName: "Combo Tiệc Ngọt (Mewi Cheesecake + Wishes Cookie)",
    cardTitle: "Combo Tiệc Ngọt (Mewi + Cookie)",
    cardTitleEn: "Party Treat Combo (Mewi + Cookie)",
    category: "combo",
    shelfId: "combo",
    statusTag: "NEW IN",
    comboPairImages: [
      "/assets/catalogue/mewi-cheesecake-12cm.jpg",
      "/assets/catalogue/wishes-cookie.jpg",
    ],
    badgeText: "270.000đ",
    priceRangeLabel: "270.000 VNĐ",
    basePrice: 270000,
    imageSrc: "/assets/catalogue/mewi-cheesecake-12cm.jpg",
    images: [
      {
        src: "/assets/catalogue/mewi-cheesecake-12cm.jpg",
        alt: "Bánh kem Mewi Cheesecake ø12cm nơ hồng",
        altEn: "Mewi Cheesecake ø12cm celebration cake",
        variantTag: "01 Mewi Cheesecake ø12cm",
        variantTagEn: "01 Mewi Cheesecake ø12cm",
      },
      {
        src: "/assets/catalogue/wishes-cookie.jpg",
        alt: "Wishes Cookie tạo hình gấu & sao",
        altEn: "Assorted collectible Wishes Cookie",
        variantTag: "01 Wishes Cookie",
        variantTagEn: "01 Wishes Cookie",
      },
    ],
    shortDesc: "01 Bánh Kem Mewi Cheesecake ø12cm + 01 Wishes Cookie — bộ quà tiệc gọn xinh đủ nến & thìa.",
    fullDesc:
      "Bộ đôi ngọt ngào chuẩn bị tiệc kỷ niệm hoặc sinh nhật cho 2–4 người: một chiếc Mewi Cheesecake mèo trắng thắt nơ hồng ø12cm kèm một chiếc Wishes Cookie bơ giòn tạo hình thủ công.",
    fullDescEn:
      "Ready-made mini birthday set for 2–4 people pairing a ø12cm white bow-eared Mewi Cheesecake with one hand-piped Wishes Cookie and pastel wish candles.",
    highlights: [
      "Gồm: 01 Mewi Cheesecake ø12cm + 01 Wishes Cookie tự chọn mẫu",
      "Miễn phí nến sao pastel, thìa ngôi sao & thiệp chúc mừng",
    ],
    highlightsEn: [
      "Includes 01 Mewi Cheesecake ø12cm + 01 Collectible Wishes Cookie",
      "Includes complimentary birthday candles, star spoons & greeting card",
    ],
    optionGroups: [
      {
        label: "Mẫu Wishes Cookie chọn kèm",
        labelEn: "Cookie Design",
        choices: COOKIE_ITEM.optionGroups[1].choices,
      },
    ],
  },

  // ── 4. BÁNH NƯỚNG (Exact 3 Catalogue files -> lg:grid-cols-3) ──
  {
    ...CINNAMON_ITEM,
  },
  {
    ...TART_ITEM,
  },
  {
    ...COOKIE_ITEM,
  },
];

export const BRAND_STORY_DOC = {
  intro:
    "WISH là tiệm bánh pastry thủ công chuyên về bánh kem nghệ thuật, cookie, cinnamon roll và tart. Tên gọi WISH mang ý nghĩa là những điều ước, thể hiện mong muốn biến những niềm vui nhỏ bé trong cuộc sống thành hiện thực qua từng chiếc bánh ngọt.",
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
    title: "Hộp Bánh Kem Lớn (Celebration Cakes)",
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
    title: "Hộp Quà Pastry & Combo (Roll / Tart / Cookie)",
    subtitle: "Hộp Sọc Ngang Viền Ren Trắng & Nốt Nhạc Sao",
    imageSrc: "/assets/packaging/packaging-size-m.png?v=31",
    highlights: [
      "Nắp gập hồng rực rỡ kết hợp sọc ngang xanh mát và đường viền ren trắng đồng bộ thẩm mỹ tiệm WISH.",
      "Họa tiết khóa nhạc và những ngôi sao 5 cánh vui mắt chạy dọc thân hộp.",
      "Lớp lót bên trong cứng cáp giúp bảo vệ trọn vẹn lớp sốt và glazing của Cinnamon Roll cùng Tart.",
    ],
  },
  {
    id: "size-s-xs",
    code: "Size S & XS",
    title: "Hộp Bánh Mini (S) & Túi Xách Quà Tặng (XS)",
    subtitle: "Hộp Khay Vàng Chanh Tươi & Túi Cửa Sổ Trái Tim",
    imageSrc: "/assets/packaging/packaging-size-s-xs.png?v=31",
    highlights: [
      "Size S: Khay đáy vàng chanh rực rỡ kết hợp viền ren hồng-trắng và ô cửa sổ vòm nhà giữ form bánh nhỏ.",
      "Size XS: Túi xách đứng sắc xanh tươi sáng, mái tam giác hồng và ô cửa sổ trái tim có cánh xinh xắn.",
      "Đi kèm thông điệp nhỏ: 'Made with sugar, spice and love' từ cửa hàng Phan Huy Ích, Gò Vấp.",
    ],
  },
];
