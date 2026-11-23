export type ProductCategory = "cakes" | "baked-goods";

export interface ProductImage {
  src: string;
  alt: string;
  variantTag?: string;
}

export interface ProductOptionGroup {
  label: string;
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
  badgeText: string;
  priceRangeLabel: string;
  basePrice: number;
  imageSrc: string;
  images: ProductImage[];
  shortDesc: string;
  fullDesc: string;
  highlights?: string[];
  notes?: string[];
  optionGroups: ProductOptionGroup[];
}

export const BRAND_CONTACT = {
  brandName: "WISH",
  slogan: "Make a Wish. Take a Bite.",
  website: "wishesvn.store",
  email: "wishbake@gmail.com",
  instagram: "@wish.bake",
  instagramUrl: "https://www.instagram.com/wish.bake/",
  address: "Phan Huy Ích, Gò Vấp, TP. Hồ Chí Minh",
  hours: "08:30 – 21:00 Daily",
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
