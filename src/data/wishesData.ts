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
    subtitleVi:
      "Đặt trước ít nhất 2 ngày • Giao bán kính 12km từ WISH Gò Vấp (Dưới 10km: 30.000đ | 10–12km: 50.000đ)",
    subtitleEn:
      "Order at least 2 days in advance • Delivery within 12km from WISH Go Vap (Under 10km: 30,000 VND | 10–12km: 50,000 VND)",
  },
  {
    id: "cakes-small",
    displayTitle: "Petite Cakes",
    titleVi: "BÁNH KEM NHỎ",
    titleEn: "PETITE CAKES & SLICES",
    subtitleVi:
      "Bánh kem nhỏ ø10cm – ø12cm & bánh lát tự thưởng mỗi ngày từ gian bếp WISH",
    subtitleEn:
      "Petite ø10cm – ø12cm cakes & daily slices handcrafted in the WISH kitchen",
  },
  {
    id: "combo",
    displayTitle: "Sweet Combos",
    titleVi: "COMBO",
    titleEn: "CURATED COMBOS & SETS",
    subtitleVi:
      "Combo 3 Tart đủ 3 vị tiết kiệm 15.000đ & Combo 6 Wishes Cookie tạo hình thủ công (tiết kiệm 30.000đ)",
    subtitleEn:
      "Assorted 3-flavor Combo 3 Tart (save 15,000 VND) & handcrafted Combo 6 Wishes Cookie box (save 30,000 VND)",
  },
  {
    id: "baked-goods",
    displayTitle: "Daily Bakes",
    titleVi: "BÁNH NƯỚNG",
    titleEn: "FRESH BAKED GOODS",
    subtitleVi:
      "Cinnamon Roll nhân kem cacao–quế, Tart vỏ puff pastry giòn xốp & Wishes Cookie tạo hình thủ công nướng mới mỗi ngày",
    subtitleEn:
      "Soft Cinnamon Roll with cocoa–cinnamon cream, crisp puff pastry Tart & handcrafted Wishes Cookie baked fresh daily",
  },
];

// Exact 12-item catalogue synced with Website.docx (3 Celebration Cakes + 4 Petite Cakes + 2 Combos + 3 Daily Bakes; VN & EN bilingual support)
export const STOREFRONT_MENU_ITEMS: WishesProduct[] = [
  // ── 1. BÁNH KEM - BÁNH SINH NHẬT (3 products) ──
  {
    id: "melon-cheesecake-18cm",
    lineNumber: "01",
    displayName: "Melon Cheesecake",
    viName: "Melon Cheesecake | ø18cm",
    cardTitle: "Melon Cheesecake | ø18cm",
    cardTitleEn: "Melon Cheesecake | ø18cm",
    category: "cakes",
    shelfId: "cakes-big",
    statusTag: "NEW IN",
    badgeText: "450.000đ",
    priceRangeLabel: "450.000 VNĐ",
    basePrice: 450000,
    imageSrc: "/assets/catalogue/melon-cheesecake-18cm.jpg",
    images: [
      {
        src: "/assets/catalogue/melon-cheesecake-18cm.jpg",
        alt: "Bánh kem sinh nhật Melon Cheesecake | ø18cm tại WISH",
        altEn: "Melon Cheesecake | ø18cm celebration cake at WISH",
        variantTag: "Melon Cheesecake | ø18cm",
        variantTagEn: "Melon Cheesecake | ø18cm",
      },
    ],
    shortDesc:
      "Melon Cheesecake soda với lớp kem phô mai béo mịn, hương dưa lưới ngọt thanh & soda tươi mát. Ít đường, không hương liệu nhân tạo.",
    fullDesc:
      "Melon Cheesecake soda với lớp kem phô mai béo mịn, kết hợp cùng hương dưa lưới ngọt thanh và soda tươi mát. Sự hòa quyện giữa vị béo nhẹ, ngọt dịu và chút chua thanh tạo nên trải nghiệm hương vị độc đáo - gợi nhớ đến những ly melon soda cổ điển của Nhật Bản, nhưng được tái hiện trong một phiên bản bánh kem đầy sáng tạo. Ít đường, không hương liệu nhân tạo.",
    fullDescEn:
      "Melon Cheesecake soda crafted with velvety cream cheese mousse, sweet cantaloupe melon aroma, and crisp soda freshness. A gentle harmony of light creaminess, delicate sweetness, and bright tartness—reimagining classic Japanese melon soda in a creative celebration cake. Low sugar, no artificial flavoring.",
    highlights: [
      "Ít đường, không hương liệu nhân tạo.",
      "Bánh sinh nhật kích thước ø18cm — đặt trước ít nhất 2 ngày để WISH chuẩn bị bánh.",
      "Giao bán kính 12km tính từ tiệm WISH Gò Vấp (Dưới 10km: 30.000đ | 10–12km: 50.000đ).",
    ],
    highlightsEn: [
      "Low sugar, no artificial flavoring.",
      "Celebration size ø18cm — please order at least 2 days in advance.",
      "Delivery within 12km from WISH Go Vap (Under 10km: 30,000 VND | 10–12km: 50,000 VND).",
    ],
    notes: [
      "Vui lòng đặt trước ít nhất 2 ngày để WISH chuẩn bị bánh. Phạm vi giao hàng 12km (Dưới 10km: 30.000đ | 10–12km: 50.000đ). Bảo quản lạnh 2°C – 6°C.",
    ],
    notesEn: [
      "Please order at least 2 days in advance. Delivery radius 12km (Under 10km: 30,000 VND | 10–12km: 50,000 VND). Keep refrigerated at 2°C – 6°C.",
    ],
    optionGroups: [],
  },
  {
    id: "signature-banoffee-20cm",
    lineNumber: "02",
    displayName: "Signature Banoffee",
    viName: "Signature Banoffee | ø20cm",
    cardTitle: "Signature Banoffee | ø20cm",
    cardTitleEn: "Signature Banoffee | ø20cm",
    category: "cakes",
    shelfId: "cakes-big",
    statusTag: "SIGNATURE",
    badgeText: "400.000đ",
    priceRangeLabel: "400.000 VNĐ",
    basePrice: 400000,
    imageSrc: "/assets/catalogue/signature-banoffee-20cm.jpg",
    images: [
      {
        src: "/assets/catalogue/signature-banoffee-20cm.jpg",
        alt: "Bánh sinh nhật Signature Banoffee | ø20cm góc chính diện tại WISH",
        altEn: "Signature Banoffee | ø20cm front sculpted view at WISH",
        variantTag: "Góc Chính Diện",
        variantTagEn: "Front View",
      },
      {
        src: "/assets/catalogue/signature-banoffee-20cm-ribbon.jpg",
        alt: "Mặt sau Signature Banoffee | ø20cm thắt nơ ruy-băng xanh mint",
        altEn: "Signature Banoffee | ø20cm back mint ribbon view",
        variantTag: "Góc Nơ Ruy-Băng",
        variantTagEn: "Back Mint Ribbon",
      },
    ],
    shortDesc:
      "Đế bánh giòn thơm bơ, caramel chuối ngọt đậm quyện kem tươi béo mịn và chút cacao đắng nhẹ.",
    fullDesc:
      "Bánh Banoffee với lớp đế bánh giòn thơm bơ, caramel chuối ngọt đậm, kết hợp cùng kem tươi béo mịn và chút cacao đắng nhẹ. Sự hòa quyện giữa vị ngọt sâu của caramel, hương chuối chín tự nhiên và độ béo mềm của kem tạo nên tổng thể hài hòa - vừa ngọt ngào, vừa đậm đà, mang đến cảm giác ấm áp và đầy cuốn hút.",
    fullDescEn:
      "Signature Banoffee cake layered on a crisp butter-toasted crust with rich banana caramel, velvety whipped cream, and a hint of bitter cocoa. Deep caramel sweetness, ripe natural banana aroma, and airy cream come together in a warm, balanced, and deeply inviting celebration cake.",
    highlights: [
      "Kích thước tiệc sinh nhật ø20cm — kèm góc mặt trước & nơ ruy-băng lụa xanh mint phía sau.",
      "Đặt bánh trước ít nhất 2 ngày để WISH chuẩn bị chỉn chu nhất.",
      "Giao bán kính 12km từ WISH Gò Vấp (Dưới 10km: 30.000đ | 10–12km: 50.000đ).",
    ],
    highlightsEn: [
      "Celebration size ø20cm — browse both front sculpted view & back mint ribbon gallery photos.",
      "Please order at least 2 days in advance so WISH can craft your cake fresh.",
      "Delivery within 12km from WISH Go Vap (Under 10km: 30,000 VND | 10–12km: 50,000 VND).",
    ],
    notes: [
      "Vui lòng đặt trước ít nhất 2 ngày để WISH chuẩn bị bánh. Giao trong phạm vi 12km (Dưới 10km: 30.000đ | 10–12km: 50.000đ). Bảo quản lạnh 2°C – 6°C; tháo ruy-băng trước khi cắt bánh.",
    ],
    notesEn: [
      "Please order at least 2 days in advance. Delivery radius 12km (Under 10km: 30,000 VND | 10–12km: 50,000 VND). Keep refrigerated at 2°C – 6°C; remove ribbon before slicing.",
    ],
    optionGroups: [],
  },
  {
    id: "signature-banoffee-ribbon-20cm",
    lineNumber: "03",
    displayName: "Signature Banoffee Ribbon",
    viName: "Signature Banoffee Nơ Mint | ø20cm",
    cardTitle: "Signature Banoffee Nơ Mint | ø20cm",
    cardTitleEn: "Signature Banoffee Ribbon | ø20cm",
    category: "cakes",
    shelfId: "cakes-big",
    statusTag: "NEW IN",
    badgeText: "400.000đ",
    priceRangeLabel: "400.000 VNĐ",
    basePrice: 400000,
    imageSrc: "/assets/catalogue/signature-banoffee-20cm-ribbon.jpg",
    images: [
      {
        src: "/assets/catalogue/signature-banoffee-20cm-ribbon.jpg",
        alt: "Bánh sinh nhật Signature Banoffee Nơ Mint | ø20cm góc nơ ruy-băng xanh mint tại WISH",
        altEn: "Signature Banoffee Ribbon | ø20cm mint ribbon view at WISH",
        variantTag: "Góc Nơ Mint",
        variantTagEn: "Mint Ribbon View",
      },
      {
        src: "/assets/catalogue/signature-banoffee-20cm.jpg",
        alt: "Bánh sinh nhật Signature Banoffee Nơ Mint | ø20cm góc chính diện tại WISH",
        altEn: "Signature Banoffee Ribbon | ø20cm front sculpted view at WISH",
        variantTag: "Góc Chính Diện",
        variantTagEn: "Front Sculpted View",
      },
    ],
    shortDesc:
      "Phiên bản thắt nơ lụa xanh mint pastel: đế bánh giòn thơm bơ, caramel chuối ngọt đậm, kem tươi béo mịn và chút cacao đắng nhẹ.",
    fullDesc:
      "Phiên bản Signature Banoffee với điểm nhấn nơ ruy-băng lụa xanh mint pastel dịu mắt trên lớp kem phủ sao tươi vui: đế bánh giòn thơm bơ, caramel chuối ngọt đậm, kết hợp cùng kem tươi béo mịn và chút cacao đắng nhẹ. Sự hòa quyện giữa vị ngọt sâu của caramel, hương chuối chín tự nhiên và độ béo mềm của kem tạo nên tổng thể hài hòa - vừa ngọt ngào, vừa đậm đà, mang đến cảm giác ấm áp và đầy cuốn hút.",
    fullDescEn:
      "Signature Banoffee adorned with a pastel mint satin bow detail over playful piped stars: a crisp butter crust layered with rich banana caramel, velvety whipped cream, and a light cocoa dusting. Deep caramel sweetness, natural ripe banana aroma, and airy cream come together in a warm, balanced celebration cake.",
    highlights: [
      "Kích thước tiệc sinh nhật ø20cm — kèm chi tiết nơ ruy-băng lụa xanh mint pastel nổi bật.",
      "Đế bánh giòn thơm bơ, caramel chuối ngọt đậm, kem tươi béo mịn & cacao đắng nhẹ.",
      "Đặt bánh trước ít nhất 2 ngày • Giao bán kính 12km từ WISH Gò Vấp (<10km: 30.000đ | 10–12km: 50.000đ).",
    ],
    highlightsEn: [
      "Celebration size ø20cm — featuring a signature pastel mint satin bow detail.",
      "Crisp butter crust, rich banana caramel, velvety whipped cream & light cocoa dusting.",
      "Order at least 2 days in advance • Delivery within 12km from WISH Go Vap (<10km: 30,000 VND | 10–12km: 50,000 VND).",
    ],
    notes: [
      "Vui lòng đặt trước ít nhất 2 ngày để WISH chuẩn bị bánh. Phạm vi giao hàng 12km (<10km: 30.000đ | 10–12km: 50.000đ). Bảo quản lạnh 2°C – 6°C; tháo ruy-băng trước khi cắt bánh.",
    ],
    notesEn: [
      "Please order at least 2 days in advance. Delivery radius 12km (<10km: 30,000 VND | 10–12km: 50,000 VND). Keep refrigerated at 2°C – 6°C; remove satin bow before slicing.",
    ],
    optionGroups: [],
  },

  // ── 2. BÁNH KEM NHỎ (4 products) ──
  {
    id: "banoffee-tux-cat-10cm",
    lineNumber: "04",
    displayName: "Banoffee tux cat",
    viName: "Banoffee tux cat | ø10cm",
    cardTitle: "Banoffee tux cat | ø10cm",
    cardTitleEn: "Banoffee tux cat | ø10cm",
    category: "cakes",
    shelfId: "cakes-small",
    statusTag: "SIGNATURE",
    badgeText: "280.000đ",
    priceRangeLabel: "280.000 VNĐ",
    basePrice: 280000,
    imageSrc: "/assets/catalogue/banoffee-tux-cat-10cm.jpg",
    images: [
      {
        src: "/assets/catalogue/banoffee-tux-cat-10cm.jpg",
        alt: "Bánh kem nhỏ Banoffee tux cat | ø10cm tại WISH",
        altEn: "Banoffee tux cat | ø10cm petite cake at WISH",
        variantTag: "Banoffee tux cat | ø10cm",
        variantTagEn: "Banoffee tux cat | ø10cm",
      },
    ],
    shortDesc:
      "Bánh Banoffee đế giòn thơm bơ, caramel chuối ngọt đậm, kem tươi béo mịn & chút cacao đắng nhẹ.",
    fullDesc:
      "Bánh Banoffee với lớp đế bánh giòn thơm bơ, caramel chuối ngọt đậm, kết hợp cùng kem tươi béo mịn và chút cacao đắng nhẹ. Sự hòa quyện giữa vị ngọt sâu của caramel, hương chuối chín tự nhiên và độ béo mềm của kem tạo nên tổng thể hài hòa - vừa ngọt ngào, vừa đậm đà, mang đến cảm giác ấm áp và đầy cuốn hút.",
    fullDescEn:
      "Petite ø10cm Banoffee tux cat cake built on a crisp buttery base with deep banana caramel, velvety whipped cream, and subtle bitter cocoa—creating a warm, balanced, and deeply tempting everyday treat.",
    highlights: [
      "Kích thước bánh kem nhỏ ø10cm tạo hình mèo Tuxedo đặc trưng từ WISH.",
      "Đế bánh giòn thơm bơ, caramel chuối chín tự nhiên & kem tươi béo mịn.",
    ],
    highlightsEn: [
      "Petite ø10cm Tuxedo Cat silhouette sculpted fresh in the WISH kitchen.",
      "Crisp butter-toasted crust, natural ripe banana caramel & airy whipped cream.",
    ],
    notes: [
      "Giữ bánh ở nhiệt độ 2°C – 6°C và dùng ngon nhất trong vòng 48 giờ kể từ khi giao.",
    ],
    notesEn: [
      "Keep refrigerated at 2°C – 6°C; best savored within 48 hours of delivery.",
    ],
    optionGroups: [],
  },
  {
    id: "mewi-cheesecake-12cm",
    lineNumber: "05",
    displayName: "Mewi Cheesecake",
    viName: "Mewi Cheesecake | ø12cm",
    cardTitle: "Mewi Cheesecake | ø12cm",
    cardTitleEn: "Mewi Cheesecake | ø12cm",
    category: "cakes",
    shelfId: "cakes-small",
    statusTag: "NEW IN",
    badgeText: "300.000đ",
    priceRangeLabel: "300.000 VNĐ",
    basePrice: 300000,
    imageSrc: "/assets/catalogue/mewi-cheesecake-12cm.jpg",
    images: [
      {
        src: "/assets/catalogue/mewi-cheesecake-12cm.jpg",
        alt: "Bánh kem nhỏ Mewi Cheesecake | ø12cm tại WISH",
        altEn: "Mewi Cheesecake | ø12cm petite cake at WISH",
        variantTag: "Mewi Cheesecake | ø12cm",
        variantTagEn: "Mewi Cheesecake | ø12cm",
      },
    ],
    shortDesc:
      "Cheesecake kem phô mai mềm mịn, béo ngậy trên đế bánh quy bơ giòn thơm. Ít đường, không hương liệu nhân tạo.",
    fullDesc:
      "Cheesecake với lớp kem phô mai mềm mịn, béo ngậy trên nền đế bánh quy bơ giòn thơm. Vị chua thanh nhẹ đặc trưng của cream cheese kết hợp cùng độ ngọt dịu và hương bơ thơm béo, tạo nên sự cân bằng tinh tế - mang đến trải nghiệm vừa cổ điển, vừa hấp dẫn trong từng miếng bánh. Ít đường, không hương liệu nhân tạo.",
    fullDescEn:
      "Silky rich cream cheese cheesecake over a crisp butter biscuit crust. The signature light tang of cream cheese meets delicate sweetness and buttery richness for a classic yet captivating balance in every bite. Low sugar, no artificial flavoring.",
    highlights: [
      "Ít đường, không hương liệu nhân tạo.",
      "Kích thước ø12cm tạo hình mèo trắng Mewi đính nơ hồng & nến sinh nhật.",
    ],
    highlightsEn: [
      "Low sugar, no artificial flavoring.",
      "Petite ø12cm white Mewi cat cheesecake adorned with pink ear bows and wish candles.",
    ],
    notes: [
      "Giữ bánh ở nhiệt độ 2°C – 6°C và dùng ngon nhất trong vòng 48 giờ kể từ khi giao.",
    ],
    notesEn: [
      "Keep refrigerated at 2°C – 6°C; best savored within 48 hours of delivery.",
    ],
    optionGroups: [],
  },
  {
    id: "banoffee-slice",
    lineNumber: "06",
    displayName: "Banoffee | Slice",
    viName: "Banoffee | Slice",
    cardTitle: "Banoffee | Slice",
    cardTitleEn: "Banoffee | Slice",
    category: "cakes",
    shelfId: "cakes-small",
    statusTag: "NEW IN",
    badgeText: "90.000đ",
    priceRangeLabel: "90.000 VNĐ",
    basePrice: 90000,
    imageSrc: "/assets/catalogue/banoffee-slice.jpg",
    images: [
      {
        src: "/assets/catalogue/banoffee-slice.jpg",
        alt: "Bánh lát Banoffee | Slice tại WISH",
        altEn: "Banoffee | Slice individual cake slice at WISH",
        variantTag: "Banoffee | Slice",
        variantTagEn: "Banoffee | Slice",
      },
    ],
    shortDesc:
      "Lát bánh Banoffee với đế giòn thơm bơ, caramel chuối ngọt đậm, kem tươi béo mịn và chút cacao đắng nhẹ.",
    fullDesc:
      "Phiên bản lát bánh cá nhân mang trọn công thức Banoffee trứ danh của WISH: lớp đế bánh giòn thơm bơ, caramel chuối chín tự nhiên ngọt đậm, kem tươi béo mịn và chút cacao đắng nhẹ — vừa vặn cho khoảnh khắc tự thưởng ngọt ngào mỗi ngày.",
    fullDescEn:
      "Individual slice from WISH’s signature Banoffee recipe: crisp buttery biscuit crust layered with deep ripe-banana caramel, airy whipped cream, and subtle bitter cocoa—made for effortless solo moments.",
    highlights: [
      "Khẩu phần 1 lát vừa vặn (90.000đ) — chuẩn vị Banoffee nhà WISH.",
      "Hòa quyện caramel chuối chín tự nhiên, kem tươi béo mịn & đế bánh giòn bơ.",
    ],
    highlightsEn: [
      "Individual slice portion (90,000 VND) crafted from WISH’s signature Banoffee recipe.",
      "Balanced ripe banana caramel, airy whipped cream & crisp butter base.",
    ],
    notes: [
      "Bảo quản lạnh 2°C – 6°C; thưởng thức ngon nhất trong ngày.",
    ],
    notesEn: [
      "Keep chilled at 2°C – 6°C; best enjoyed on the day of delivery.",
    ],
    optionGroups: [],
  },
  {
    id: "cheesecake-slice",
    lineNumber: "07",
    displayName: "Cheesecake | Slice",
    viName: "Cheesecake | Slice",
    cardTitle: "Cheesecake | Slice",
    cardTitleEn: "Cheesecake | Slice",
    category: "cakes",
    shelfId: "cakes-small",
    statusTag: "SIGNATURE",
    badgeText: "85.000đ",
    priceRangeLabel: "85.000 VNĐ",
    basePrice: 85000,
    imageSrc: "/assets/catalogue/cheesecake-slice.jpg",
    images: [
      {
        src: "/assets/catalogue/cheesecake-slice.jpg",
        alt: "Bánh lát Cheesecake | Slice tại WISH",
        altEn: "Cheesecake | Slice individual cake slice at WISH",
        variantTag: "Cheesecake | Slice",
        variantTagEn: "Cheesecake | Slice",
      },
    ],
    shortDesc:
      "Lát bánh Cheesecake kem phô mai mềm mịn trên đế bánh quy bơ giòn thơm. Ít đường, không hương liệu nhân tạo.",
    fullDesc:
      "Phiên bản lát bánh cá nhân giữ nguyên công thức Cheesecake ít đường của WISH: lớp kem phô mai mềm mịn, béo ngậy với vị chua thanh nhẹ đặc trưng trên nền đế bánh quy bơ giòn thơm. Ít đường, không hương liệu nhân tạo.",
    fullDescEn:
      "Individual slice of WISH’s low-sugar Cheesecake recipe: silky rich cream cheese with its signature gentle tang resting atop a crisp butter biscuit crust. Low sugar, no artificial flavoring.",
    highlights: [
      "Ít đường, không hương liệu nhân tạo.",
      "Khẩu phần 1 lát vừa vặn (85.000đ) — giữ trọn độ mềm mịn cổ điển của cream cheese.",
    ],
    highlightsEn: [
      "Low sugar, no artificial flavoring.",
      "Individual slice portion (85,000 VND) preserving silky classic cream cheese balance.",
    ],
    notes: [
      "Bảo quản lạnh 2°C – 6°C; thưởng thức ngon nhất trong ngày.",
    ],
    notesEn: [
      "Keep chilled at 2°C – 6°C; best enjoyed on the day of delivery.",
    ],
    optionGroups: [],
  },

  // ── 3. COMBO (2 products) ──
  {
    id: "combo-3-tart",
    lineNumber: "08",
    displayName: "Combo 3 Tart",
    viName: "Combo 3 Tart",
    cardTitle: "Combo 3 Tart",
    cardTitleEn: "Combo 3 Tart",
    category: "combo",
    shelfId: "combo",
    statusTag: "SIGNATURE",
    badgeText: "120.000đ",
    priceRangeLabel: "120.000 VNĐ",
    basePrice: 120000,
    imageSrc: "/assets/catalogue/tart.jpg",
    images: [
      {
        src: "/assets/catalogue/tart.jpg",
        alt: "Combo 3 Tart đủ 3 vị tại WISH",
        altEn: "Combo 3 Tart featuring all 3 flavors at WISH",
        variantTag: "Combo 3 Tart",
        variantTagEn: "Combo 3 Tart",
      },
    ],
    shortDesc:
      "Gồm đủ 3 vị: Tart trứng sữa ube, Tart trứng nhân kem trứng, Tart socola. Vỏ puff pastry giòn xốp • Ít đường, không phẩm màu, không chất phụ gia nhân tạo.",
    fullDesc:
      "Gồm đủ 3 vị: Tart trứng sữa ube, Tart trứng nhân kem trứng, Tart socola. Vỏ puff pastry giòn xốp • Ít đường, không phẩm màu, không chất phụ gia nhân tạo (tiết kiệm 15.000đ so với mua lẻ).",
    fullDescEn:
      "Includes all 3 signature flavors: Ube Milk Egg Tart, Custard Egg Tart, and Chocolate Tart. Crisp flaky puff pastry shell • Low sugar, no food coloring, no artificial additives (save 15,000 VND vs. buying individually).",
    highlights: [
      "Gồm đủ 3 vị: Tart trứng sữa ube, Tart trứng nhân kem trứng, Tart socola.",
      "Vỏ puff pastry giòn xốp • Ít đường, không phẩm màu, không chất phụ gia nhân tạo.",
      "Tiết kiệm 15.000đ so với mua lẻ 3 chiếc (45.000đ/chiếc).",
    ],
    highlightsEn: [
      "Complete 3-flavor set: Ube Milk Egg Tart, Custard Egg Tart, Chocolate Tart.",
      "Crisp puff pastry shell • Low sugar, no food coloring, no artificial additives.",
      "Save 15,000 VND compared to 3 individual tarts (45,000 VND each).",
    ],
    notes: [
      "Ngon nhất khi dùng trong ngày để giữ trọn độ giòn xốp của vỏ puff pastry.",
    ],
    notesEn: [
      "Best enjoyed on the day of baking to preserve the crisp flaky puff pastry crust.",
    ],
    optionGroups: [],
  },
  {
    id: "combo-6-wishes-cookie",
    lineNumber: "09",
    displayName: "Wishes Cookie Box",
    viName: "Combo 6 Wishes Cookie",
    cardTitle: "Combo 6 Wishes Cookie",
    cardTitleEn: "Wishes Cookie Box (6 Pcs)",
    category: "combo",
    shelfId: "combo",
    statusTag: "SIGNATURE",
    badgeText: "120.000đ",
    priceRangeLabel: "120.000 VNĐ",
    basePrice: 120000,
    imageSrc: "/assets/catalogue/wishes-cookie.jpg",
    images: [
      {
        src: "/assets/catalogue/wishes-cookie.jpg",
        alt: "Combo 6 Wishes Cookie đủ 6 loại tạo hình thủ công tại WISH",
        altEn: "Wishes Cookie Box (6 Pcs) assorted handcrafted cookies at WISH",
        variantTag: "Combo 6 Wishes Cookie",
        variantTagEn: "Wishes Cookie Box (6 Pcs)",
      },
    ],
    shortDesc:
      "Hộp đủ 6 loại bánh Wishes Cookie tạo hình thủ công từ gian bếp WISH (tiết kiệm 30.000đ so với mua lẻ).",
    fullDesc:
      "Combo 6 Wishes Cookie gồm trọn bộ 6 loại bánh quy bơ tạo hình thủ công nướng mới mỗi ngày tại gian bếp WISH — ngoài giòn thơm bơ, trong mềm dẻo nhẹ, ít đường và không chất bảo quản (tiết kiệm 30.000đ so với mua lẻ 6 chiếc).",
    fullDescEn:
      "Curated Wishes Cookie Box featuring all 6 handcrafted butter cookie designs baked fresh daily in the WISH kitchen—crisp buttery edges, tender chewy centers, low sugar, and no preservatives (save 30,000 VND compared to 6 individual cookies).",
    highlights: [
      "Hộp gồm đủ 6 loại bánh Wishes Cookie tạo hình thủ công từ gian bếp WISH.",
      "Tiết kiệm 30.000đ so với mua lẻ 6 chiếc (25.000đ/chiếc).",
      "Đóng hộp gọn đẹp, thích hợp thưởng thức cùng trà chiều hoặc làm quà tặng.",
    ],
    highlightsEn: [
      "Includes all 6 signature handcrafted Wishes Cookie designs from the WISH kitchen.",
      "Save 30,000 VND compared to buying 6 individual cookies (25,000 VND each).",
      "Neatly boxed for afternoon tea breaks or sweet gifting.",
    ],
    notes: [
      "Bảo quản hộp kín ở nơi thoáng mát; giữ giòn thơm lên đến 7 ngày.",
    ],
    notesEn: [
      "Store airtight in a cool dry spot; stays crisp and buttery for up to 7 days.",
    ],
    optionGroups: [],
  },

  // ── 4. BÁNH NƯỚNG (3 products) ──
  {
    id: "cinnamon-roll",
    lineNumber: "10",
    displayName: "Cinnamon Roll",
    viName: "Cinnamon Roll",
    cardTitle: "Cinnamon Roll",
    cardTitleEn: "Cinnamon Roll",
    category: "baked-goods",
    shelfId: "baked-goods",
    statusTag: "NEW IN",
    badgeText: "55.000đ",
    priceRangeLabel: "55.000 VNĐ",
    basePrice: 55000,
    imageSrc: "/assets/catalogue/cinnamon-roll.jpg",
    images: [
      {
        src: "/assets/catalogue/cinnamon-roll.jpg",
        alt: "Cinnamon Roll mềm xốp nhân kem cacao–quế tại WISH",
        altEn: "Soft Cinnamon Roll with cocoa–cinnamon cream and sugar glaze at WISH",
        variantTag: "Cinnamon Roll",
        variantTagEn: "Cinnamon Roll",
      },
    ],
    shortDesc:
      "Bánh cuộn quế mềm xốp, nhân kem cacao–quế, phủ lớp glaze đường.",
    fullDesc:
      "Bánh cuộn quế mềm xốp, nhân kem cacao–quế, phủ lớp glaze đường.",
    fullDescEn:
      "Soft, pillowy cinnamon roll layered with cocoa–cinnamon cream and finished with a light sugar glaze.",
    highlights: [
      "Bánh cuộn quế mềm xốp kết hợp nhân kem cacao–quế thơm ấm.",
      "Phủ lớp glaze đường mịn màng, nướng mới mỗi ngày tại gian bếp WISH.",
    ],
    highlightsEn: [
      "Soft spiral pastry swirled with rich cocoa–cinnamon cream.",
      "Finished with a delicate sugar glaze, baked fresh every day.",
    ],
    notes: [
      "Ngon nhất khi thưởng thức ấm; có thể quay nhẹ 15 giây trước khi dùng để lớp glaze tan mềm.",
    ],
    notesEn: [
      "Best enjoyed warm; gently warm for 15 seconds before serving.",
    ],
    optionGroups: [],
  },
  {
    id: "tart",
    lineNumber: "11",
    displayName: "Tart",
    viName: "Tart",
    cardTitle: "Tart",
    cardTitleEn: "Tart",
    category: "baked-goods",
    shelfId: "baked-goods",
    statusTag: "SIGNATURE",
    badgeText: "45.000đ",
    priceRangeLabel: "45.000 VNĐ",
    basePrice: 45000,
    imageSrc: "/assets/catalogue/tart.jpg",
    images: [
      {
        src: "/assets/catalogue/tart.jpg",
        alt: "Bánh Tart vỏ puff pastry giòn xốp 3 vị tại WISH",
        altEn: "Crisp puff pastry Tart in 3 flavors at WISH",
        variantTag: "3 Vị Tart WISH",
        variantTagEn: "3 WISH Tart Flavors",
      },
    ],
    shortDesc:
      "Vỏ puff pastry giòn xốp. Ít đường, không phẩm màu, không chất phụ gia nhân tạo.",
    fullDesc:
      "Vỏ puff pastry giòn xốp. Ít đường, không phẩm màu, không chất phụ gia nhân tạo. Có 3 loại để lựa chọn: Tart trứng sữa ube, Tart trứng nhân kem trứng, Tart socola.",
    fullDescEn:
      "Crisp, flaky puff pastry shell. Low sugar, no food coloring, no artificial additives. Available in 3 flavors: Ube Milk Egg Tart, Custard Egg Tart, and Chocolate Tart.",
    highlights: [
      "Có 3 loại để lựa chọn: Tart trứng sữa ube, Tart trứng nhân kem trứng, Tart socola.",
      "Vỏ puff pastry giòn xốp • Ít đường, không phẩm màu, không chất phụ gia nhân tạo.",
    ],
    highlightsEn: [
      "Choose from 3 flavors: Ube Milk Egg Tart, Custard Egg Tart, Chocolate Tart.",
      "Crisp puff pastry shell • Low sugar, no food coloring, no artificial additives.",
    ],
    notes: [
      "Thưởng thức trong ngày để giữ trọn độ giòn xốp của lớp vỏ puff pastry.",
    ],
    notesEn: [
      "Enjoy on the day of baking to preserve the crisp puff pastry shell.",
    ],
    optionGroups: [
      {
        label: "Chọn loại bánh Tart (Flavor)",
        labelEn: "Select Tart Flavor",
        choices: [
          {
            id: "ube-egg-tart",
            label: "Tart trứng sữa ube",
            labelEn: "Ube Milk Egg Tart",
          },
          {
            id: "custard-egg-tart",
            label: "Tart trứng nhân kem trứng",
            labelEn: "Custard Egg Tart",
          },
          {
            id: "choco-tart",
            label: "Tart socola",
            labelEn: "Chocolate Tart",
          },
        ],
      },
    ],
  },
  {
    id: "wishes-cookie",
    lineNumber: "12",
    displayName: "Wishes Cookie",
    viName: "Wishes Cookie",
    cardTitle: "Wishes Cookie",
    cardTitleEn: "Wishes Cookie",
    category: "baked-goods",
    shelfId: "baked-goods",
    statusTag: "SIGNATURE",
    badgeText: "25.000đ",
    priceRangeLabel: "25.000 VNĐ",
    basePrice: 25000,
    imageSrc: "/assets/catalogue/wishes-cookie.jpg",
    images: [
      {
        src: "/assets/catalogue/wishes-cookie.jpg",
        alt: "Bánh quy bơ thủ công Wishes Cookie 6 mẫu tạo hình tại WISH",
        altEn: "Wishes Cookie 6 handcrafted butter cookie designs at WISH",
        variantTag: "6 Mẫu Wishes Cookie",
        variantTagEn: "6 Cookie Designs",
      },
    ],
    shortDesc:
      "Bánh quy bơ thủ công ngoài giòn trong dẻo mềm với 6 mẫu tạo hình nướng mới mỗi ngày. Ít đường, không chất bảo quản.",
    fullDesc:
      "Wishes Cookie là dòng bánh quy bơ thủ công nướng mới mỗi ngày tại gian bếp WISH: vỏ ngoài giòn thơm bơ, phần nhân bên trong mềm dẻo vừa phải cùng 6 mẫu trang trí kem bơ tinh nghịch đặc trưng. Ít đường, không chất bảo quản — linh hoạt chọn mua lẻ từng chiếc (25.000đ) hoặc hộp đủ 6 loại (120.000đ, tiết kiệm 30.000đ).",
    fullDescEn:
      "Artisanal crisp-outside, chewy-inside butter cookies baked fresh daily in the WISH kitchen across 6 signature character designs. Low sugar, no preservatives — order single pieces (25,000 VND each) or upgrade to the Box of 6 Varieties (120,000 VND, save 30,000 VND).",
    highlights: [
      "Bánh quy bơ thủ công nướng mới mỗi ngày — vỏ ngoài giòn thơm, bên trong dẻo mềm.",
      "Ít đường, không chất bảo quản với 6 mẫu tạo hình độc quyền từ gian bếp WISH.",
      "Chọn mua lẻ 25.000đ/chiếc hoặc hộp đủ 6 loại 120.000đ (tiết kiệm 30.000đ).",
    ],
    highlightsEn: [
      "Artisanal butter cookies baked fresh daily — crisp edges with a tender chewy center.",
      "Low sugar, no preservatives across 6 signature WISH character designs.",
      "Choose single piece (25,000 VND) or Box of 6 Varieties (120,000 VND — save 30,000 VND).",
    ],
    notes: [
      "Ngon nhất khi dùng trong ngày hoặc bảo quản hộp kín nơi thoáng mát tối đa 7 ngày.",
    ],
    notesEn: [
      "Best enjoyed fresh on the day of baking or stored airtight in a cool dry spot for up to 7 days.",
    ],
    optionGroups: [
      {
        label: "Quy cách chọn bánh",
        labelEn: "Pack Option",
        choices: [
          {
            id: "single-piece",
            label: "Mua lẻ 1 chiếc (25.000đ)",
            labelEn: "Single Piece (25,000 VND)",
            overridePrice: 25000,
          },
          {
            id: "box-6-pcs",
            label: "Hộp đủ 6 loại (120.000đ — Tiết kiệm 30k)",
            labelEn: "Box of 6 Varieties (120,000 VND — Save 30k)",
            overridePrice: 120000,
          },
        ],
      },
      {
        label: "Chọn mẫu cookie (6 loại)",
        labelEn: "Select Cookie Style (6 Designs)",
        choices: [
          {
            id: "assorted-6-mix",
            label: "Ngẫu nhiên / Đủ cả 6 mẫu",
            labelEn: "Chef's Pick / Assorted All 6 Styles",
          },
          {
            id: "mint-twin-bears",
            label: "Đôi Gấu Chăn Bạc Hà (Twin Bears Blanket)",
            labelEn: "Mint Blanket Twin Bears",
          },
          {
            id: "dark-choco-bear",
            label: "Socola Đen Gấu Vàng (Dark Choco Bear)",
            labelEn: "Dark Choco Yellow Bear",
          },
          {
            id: "purple-star-swirl",
            label: "Kem Xoắn Ngôi Sao Vàng (Star Swirl)",
            labelEn: "Purple Bear Star Swirl",
          },
          {
            id: "pink-sleeping-bear",
            label: "Kem Hồng Gấu Ngủ (Pink Swirl Bear)",
            labelEn: "Pink Cream Sleeping Bear",
          },
          {
            id: "duo-green-yellow",
            label: "Gấu Xanh – Vàng Cổ Điển (Duo Bears)",
            labelEn: "Green & Yellow Duo Bears",
          },
          {
            id: "mint-star-bar",
            label: "Thanh Bạc Hà Ngôi Sao (Mint Star Bar)",
            labelEn: "Mint Striped Star Bar",
          },
        ],
      },
    ],
  },
];

export const WISHES_PRODUCTS: WishesProduct[] = STOREFRONT_MENU_ITEMS;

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
