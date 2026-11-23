export type ProductCategory = "cakes" | "baked-goods";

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
  displayName: string; // ASCII for A Butterfly Ona Daffodil
  viName: string;
  category: ProductCategory;
  badgeText: string;
  priceRangeLabel: string;
  basePrice: number;
  imageSrc: string;
  gallery?: { label: string; src: string }[];
  shortDesc: string;
  fullDesc: string;
  highlights?: string[];
  notes?: string[];
  optionGroups: ProductOptionGroup[];
}

export const BRAND_CONTACT = {
  brandName: "WISHES",
  slogan: "Make a Wish. Take a Bite.",
  website: "wishesbake.com",
  email: "wishesbake@gmail.com",
  instagram: "@wishes.bake",
  instagramUrl: "https://www.instagram.com/wishes.bake/",
  address: "Phan Huy Ích, Gò Vấp, TP. Hồ Chí Minh",
  hours: "08:00 – 21:30 (Thứ 2 – Chủ Nhật)",
};

export const BRAND_COLORS = [
  { name: "Canvas White", hex: "#FFFFFF", role: "Nền chính (Editorial Canvas)" },
  { name: "Hot Pink", hex: "#FF2E9B", role: "Chủ đạo 1 • Logo • Ren hồng • CTA" },
  { name: "Soft Pink", hex: "#FE82DE", role: "Ren nền • Điểm nhấn mềm" },
  { name: "Electric Cyan", hex: "#00E5FF", role: "Chủ đạo 2 • Khung • Tag • Sọc" },
  { name: "Neon Lime", hex: "#CEFF05", role: "Sticker • Ngôi sao • Điểm sáng" },
  { name: "Star Yellow", hex: "#FFF96D", role: "Họa tiết sao • Tag nổi bật" },
];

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
    shortDesc:
      "Bánh ngàn lớp lên men tự nhiên giòn rụm, phủ sốt hồng & hạt trai ngọt ngào.",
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
    gallery: [
      { label: "Bánh cuộn cốm sao", src: "/assets/products/cinnamon-roll-stars.png" },
      { label: "Khay bánh ấm nóng", src: "/assets/products/cinnamon-rolls-tray.jpg" },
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
    gallery: [
      { label: "Gấu đắp chăn xanh hồng", src: "/assets/products/cookie-bear-blanket.png" },
      { label: "Ngôi sao xoáy & Gấu tím", src: "/assets/products/cookie-star-swirl.png" },
      { label: "Đôi gấu xanh vàng", src: "/assets/products/cookie-bear-twin.png" },
      { label: "Sô-cô-la Gấu vàng", src: "/assets/products/cookie-bear-choco.png" },
      { label: "Gấu hồng bơ giòn", src: "/assets/products/cookie-bear-pink.png" },
    ],
    shortDesc:
      "Đa dạng kết cấu từ giòn tan, giòn rụm đến mềm dẻo; dễ tùy chỉnh tạo hình gấu & sao.",
    fullDesc:
      "Bánh quy nướng nhỏ thủ công với nhiều kết cấu từ giòn tan, giòn rụm đến mềm dẻo tùy phương pháp nướng. Bộ sưu tập tạo hình Gấu đắp chăn xanh hồng, Gấu tím ngôi sao và Gấu sô-cô-la mang lại niềm vui thị giác tức thì.",
    highlights: [
      "Đa dạng hương vị & kết cấu (giòn tan, giòn rụm, mềm dẻo)",
      "Dễ tùy chỉnh tạo hình, tiện lợi làm quà tặng hoặc ăn nhẹ",
      "Bảo quản được khá lâu trong hộp kín",
    ],
    notes: [
      "Lưu ý bảo quản: Bánh có thể giảm độ giòn nếu để ngoài không khí ẩm; dễ vỡ khi va chạm mạnh.",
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
    shortDesc:
      "Vỏ tart ngàn lớp giòn xốp ôm trọn nhân kem trứng nướng cháy cạnh cùng 8 hương vị.",
    fullDesc:
      "Egg Tart gồm lớp vỏ bánh ngọt/bột ngàn lớp bên ngoài nướng vàng ươm, bên trong là nhân kem trứng mềm tan. Phục vụ đầy đủ 8 hương vị phổ biến được yêu thích nhất tại WISHES.",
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
    gallery: [
      { label: "Mèo Trắng Sao Hồng", src: "/assets/products/cake-cat-white.png" },
      { label: "Mèo Đen Tai Xoắn", src: "/assets/products/cake-cat-black.png" },
      { label: "Mèo Sao Cherry", src: "/assets/products/cake-cat-star-white.jpg" },
      { label: "Mèo Tie-Dye Nơ Hồng", src: "/assets/products/cake-cat-rainbow.jpg" },
      { label: "Mèo Kính Ngôi Sao", src: "/assets/products/cake-cat-glasses.jpg" },
    ],
    shortDesc:
      "Bánh kem tạo hình độc bản 12cm & 16cm với 3 vị Signature (Cheesecake, Tiramisu, Red Velvet) hoặc Custom.",
    fullDesc:
      "Hiện thực hóa USP 'Visual Cake Artistry' của WISHES: mỗi chiếc Big Cake kích thước 12cm hoặc 16cm mang hình dáng nhân vật mèo độc đáo, bảng màu pop-pastel nổi bật và 3 dòng cốt vị Signature hoặc thiết kế Custom theo điều ước.",
    highlights: [
      "2 kích thước tiêu chuẩn: 12cm (220.000–320.000đ) & 16cm (350.000–450.000đ)",
      "3 hương vị Signature: Cheesecake, Tiramisu, Red Velvet + Custom",
      "Đóng hộp WISHES Size L kèm thìa ngôi sao",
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
    gallery: [
      { label: "Mèo Đen Mini 10cm", src: "/assets/products/cake-cat-black.png" },
      { label: "Mèo Trắng Mini 10cm", src: "/assets/products/cake-cat-white.png" },
    ],
    shortDesc:
      "Phiên bản bánh kem 10cm có sẵn mỗi ngày — ăn bánh bất cứ lúc nào bạn muốn tự thưởng.",
    fullDesc:
      "Small Cakes kích thước 10cm luôn có sẵn hằng ngày tại tủ bánh WISHES, dành riêng cho những khoảnh khắc không cần dịp đặc biệt: ăn bánh khi vui, khi buồn, khi mệt hoặc chỉ đơn giản là lúc lên cơn thèm.",
    highlights: [
      "Kích thước 10cm gọn xinh — Available Daily (có sẵn hằng ngày)",
      "Giá dễ tiếp cận: 75.000 – 150.000 VNĐ",
      "Đóng hộp WISHES Size S tiện mang về",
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
    "WISHES là thương hiệu bánh pastry tập trung vào các dòng bánh thủ công gồm bánh kem, cookie, cinnamon roll, egg tart và croissant. Tên gọi WISHES mang ý nghĩa là những điều ước, thể hiện mong muốn biến những niềm vui nhỏ bé trong cuộc sống thành hiện thực qua từng chiếc bánh ngọt.",
  story:
    "WISHES tin rằng những điều ước không nhất thiết phải là những ước mơ lớn lao. Đôi khi, một điều ước đơn giản chỉ là chiếc bánh bạn đang thèm, một hương vị gợi nhớ ký ức thân thương hay một món quà ngọt ngào dành tặng người mình yêu quý.",
  bigIdea: {
    title: "WISH for our WISHES",
    subtitle: "The Sweet Revenge of an Adult",
    insight:
      "Khi còn nhỏ, ta thường phải chờ người lớn đồng ý, chờ có tiền hoặc chờ đúng dịp mới được ăn chiếc bánh mình thích. Khi trưởng thành, ta có quyền tự quyết định — nhưng đôi khi vẫn giữ thói quen trì hoãn niềm vui của chính mình.",
    creativeIdea:
      "Màn trả thù ngọt ngào của người lớn: tự trao cho mình những điều ngọt ngào mà tuổi thơ từng phải chờ đợi.",
    keyMessage:
      "Bạn không cần một lý do để tự thưởng cho bản thân. Hãy ăn bánh khi vui, khi buồn, khi mệt, hay đơn giản chỉ là lúc thèm bánh.",
  },
  directions: [
    "Sản phẩm bánh thủ công, tươi mới mỗi ngày.",
    "Hương vị sáng tạo, kết hợp giữa sự quen thuộc và mới lạ.",
    "Hình thức sản phẩm được chăm chút, mang tính thẩm mỹ cao.",
  ],
  coreValues: [
    {
      en: "Creativity",
      vi: "Sáng tạo",
      desc: "Không ngừng khám phá hương vị, kết cấu và ý tưởng trang trí mới.",
      color: "#FF2E9B",
    },
    {
      en: "Craftsmanship",
      vi: "Tay nghề thủ công",
      desc: "Chú trọng sự tỉ mỉ và chỉn chu trong từng chiếc bánh.",
      color: "#00E5FF",
    },
    {
      en: "Freshness",
      vi: "Sự tươi mới",
      desc: "Mang đến những mẻ bánh mới ra lò mỗi ngày, giữ trọn hương vị.",
      color: "#CEFF05",
    },
    {
      en: "Delight",
      vi: "Sự hân hoan",
      desc: "Tạo nên những niềm vui nhỏ bé qua trải nghiệm thưởng thức bánh.",
      color: "#FFF96D",
    },
  ],
  personalities: [
    { en: "Warm", vi: "Ấm áp", desc: "Thân thiện, gần gũi và dễ chịu." },
    { en: "Thoughtful", vi: "Tận tâm", desc: "Chú trọng từng chi tiết nhỏ nhất." },
    { en: "Playful", vi: "Vui tươi & Diệu kỳ", desc: "Đánh thức sự tò mò và niềm vui bất ngờ." },
    { en: "Charming", vi: "Duyên dáng", desc: "Ngọt ngào kết hợp thẩm mỹ tinh tế." },
  ],
  usps: [
    {
      title: "Visual Cake Artistry",
      viTitle: "Nghệ thuật trang trí bánh kem",
      desc: "WISHES biến bánh kem thành những tác phẩm nghệ thuật ăn được với tạo hình độc đáo, dễ nhận diện và ghi nhớ ngay từ ánh nhìn đầu tiên.",
    },
    {
      title: "Flavor Experiences",
      viTitle: "Trải nghiệm hương vị đa tầng",
      desc: "Kết hợp những hương vị mới lạ, kết cấu tương phản và nguyên liệu bất ngờ trong cùng một chiếc bánh.",
    },
  ],
  tvcScenes: [
    {
      scene: "Scene 01",
      title: "After Work",
      viTitle: "Tan làm mệt mỏi",
      setting: "Bàn ăn tại nhà — Ánh sáng tối giản",
      summary:
        "Nhân vật trở về nhà sau ngày dài mệt mỏi, tay ôm đồ đạc và chiếc hộp bánh WISHES. Khi gục xuống bàn ăn, ánh mắt chạm vào khung cửa sổ hộp bánh — mở ra cú whip tilt-up chuyển cảnh.",
      shots: [
        "Shot 1.1: Bước vào nhà cùng hộp bánh WISHES trên tay, đặt đồ ngổn ngang lên bàn.",
        "Shot 1.2–1.3: Thở dài gục xuống bàn, máy lia sang trái hé lộ cửa sổ hộp bánh.",
        "Shot 1.4: Khoảnh khắc thưởng thức trọn vẹn miếng bánh ngon đầu tiên.",
      ],
    },
    {
      scene: "Scene 02",
      title: "A Wish Come True",
      viTitle: "Điều ước thành hiện thực",
      setting: "Không gian tiệm bánh bùng nổ sắc màu",
      summary:
        "Bật dậy từ dưới bàn bếp trong căn phòng tràn ngập bột mì, phới đánh trứng, cốm ngôi sao bay tung trong không trung cùng bảng màu #FF2E9B, #00E5FF, #CEFF05, #FFF96D.",
      shots: [
        "Shot 2.1–2.3: Whip pan up — nhân vật háo hức cầm phới & tô bột.",
        "Shot 2.4: Khuấy bột nhanh, bột mì bay khắp không gian -> chuyển trắng toàn khung hình.",
        "Shot 2.5–2.8: Rắc cốm ngôi sao lấp lánh, đặt bánh vào hộp WISHES và xoay 180°.",
      ],
    },
    {
      scene: "Scene 03",
      title: "Enjoy The Moment",
      viTitle: "Màn trả thù ngọt ngào",
      setting: "Hiện tại — Tự do thưởng thức",
      summary:
        "Trở về hiện tại với nụ cười rạng rỡ. Không cần chờ dịp lễ hay sự cho phép của ai — chiếc bánh hôm nay là phần thưởng bạn tự tặng cho chính mình.",
      shots: [
        "Thông điệp: You don't need a reason to treat yourself.",
        "Eat cake when you're happy, sad, tired, or simply craving cake.",
      ],
    },
  ],
};

export const PACKAGING_ITEMS = [
  {
    id: "size-l",
    code: "Size L",
    title: "Hộp Bánh Kem Lớn (Big Cakes 12–16cm)",
    subtitle: "Dieline Ngôi Nhà Mái Hồng & Sọc Electric Cyan",
    imageSrc: "/assets/packaging/packaging-size-l.png",
    highlights: [
      "Mặt ngoài: sọc trắng – Electric Cyan #00E5FF, mái hồng #FF2E9B, cửa sổ ngôi sao & vòm mái nhà.",
      "Mặt trong: nền hồng pastel chấm bi cyan, kệ bánh minh họa và đồng hồ ngôi sao.",
      "In khẩu hiệu 'Make a wish. Take a bite' và thông tin sản xuất WISHES.",
    ],
  },
  {
    id: "size-m",
    code: "Size M",
    title: "Hộp Quà Pastry & Combo (Croissant / Roll / Tart)",
    subtitle: "Dieline Sọc Ngang Rèm Ren Trắng & Nốt Nhạc Sao",
    imageSrc: "/assets/packaging/packaging-size-m.png",
    highlights: [
      "Nắp gập #FF2E9B nổi bật kết hợp sọc ngang cyan và viền ren trắng đồng bộ website.",
      "Họa tiết khóa nhạc & ngôi sao 5 cánh bất đối xứng chạy dọc thân hộp.",
      "Lót trong #00E5FF đồng bộ, bảo vệ lớp glazing của Croissant và Cinnamon Roll.",
    ],
  },
  {
    id: "size-s-xs",
    code: "Size S & XS",
    title: "Hộp Bánh Mini 10cm (S) & Túi Xách Quà Tặng (XS)",
    subtitle: "Dieline Neon Lime #CEFF05 & Túi Quà Cửa Sổ Trái Tim",
    imageSrc: "/assets/packaging/packaging-size-s-xs.png",
    highlights: [
      "Size S: Khay đáy Neon Lime #CEFF05, viền ren hồng-trắng và cửa sổ vòm nhà.",
      "Size XS: Túi xách đứng nền #00E5FF, mái tam giác #FF2E9B và cửa sổ trái tim có cánh.",
      "Thông điệp nhỏ: 'Made with sugar, spice and love' • Phan Huy Ích, Gò Vấp.",
    ],
  },
];
