/** Một phòng chơi: thành viên, giai đoạn, đồng hồ. Không biết gì về WebSocket. */
import { randomBytes, randomInt } from 'node:crypto';
import { botNghi } from '../luat/bot.ts';
import { moTran, TRO, type Tran } from '../luat/cac-tro.ts';
import { CHE_DO, O_BAN_TRA, docChat, type BanMo, type CheDo, type GiaiDoan, type HoSo, type LenMayChu, type PhongNhin, type ThanhVien, type XuongWeb } from '../luat/giao-thuc.ts';
import { PHAI, PHAI_CO_NU, type Gioi, type HanhDong, type LoaiLa, type SuKien, type Van } from '../luat/kieu.ts';
import { CHO_BOC_MS, LUAT_MS, LUOT_MS, MAT_KET_NOI_MS, NHAP_TIEC_MS, NHET_MS, RA_MAT_MOI_NGUOI_MS, tongThoiLuong } from '../luat/nhip.ts';
import { hanhDong, khongAiBoc, LoiLuat, nhinSuKien, nhinVan, roiVan, taoVan, type NgauNhien } from '../luat/van.ts';

export const TOI_DA = 5;
export const TOI_THIEU = 3;
/** Đủ lâu để chủ bàn sang ứng dụng khác gửi link rồi quay lại. */
const DON_PHONG_CHO_MS = 5 * 60_000;
/** Mỗi người nói được chừng này câu trong một khoảng, để không ai lấp kín màn hình cả bàn. */
const CHAT_NHIEU_NHAT = 5;
const CHAT_KHOANG_MS = 6000;
const TEN_MAY: { ten: string; gioi: Gioi }[] = [
  { ten: 'Đệ Nhất Đứng Nhìn', gioi: 'nu' },
  { ten: 'Lão Tam Mất Dép', gioi: 'nam' },
  { ten: 'Cô Tư Bán Chổi', gioi: 'nu' },
  { ten: 'Thầy Bảy Quên Bài', gioi: 'nam' },
];

interface Nguoi extends ThanhVien {
  the: string;
  gui: ((m: XuongWeb) => void) | null;
  biet: LoaiLa[];
  donDep: NodeJS.Timeout | null;
  /** Lúc nói những câu gần đây. */
  daNoi: number[];
}

export class Phong {
  readonly ma: string;
  nguoi: Nguoi[] = [];
  giaiDoan: GiaiDoan = 'cho';
  /** Mỗi ván chỉ có một trong hai, tùy `cheDo`. */
  van: Van | null = null;
  tran: Tran | null = null;
  trongTu: number | null = null; // lúc người thật cuối cùng mất kết nối
  private kin = false;
  private cheDo: CheDo = 'bai';
  /** Thẻ của những người bị mời ra: cầm thẻ này thì không vào lại được. */
  private daMoiRa = new Set<string>();
  private daBoQua = new Set<string>();
  private khoaDen = 0;
  private hanChot: number | null = null;
  /** Hạn của lượt này nếu người đang đi có mặt; `hanChot` có thể sớm hơn khi họ rớt mạng. */
  private hanDu = 0;
  private dongHo: NodeJS.Timeout | null = null;
  private dongHoMay: NodeJS.Timeout[] = [];
  private soLanRa = 0;
  private readonly rng: NgauNhien;

  constructor(ma: string, rng: NgauNhien = () => randomInt(2 ** 32) / 2 ** 32) {
    this.ma = ma;
    this.rng = rng;
  }

  // ---- Vào, ra ----

  vao(hoSo: HoSo, the: string | undefined, gui: (m: XuongWeb) => void, tiep = false): string {
    if (the && this.daMoiRa.has(the)) throw new LoiLuat('Chủ bàn đã mời bạn ra khỏi bàn này.');
    const cu = the ? this.nguoi.find((n) => n.the === the && !n.may && (tiep || !n.ketNoi || this.giaiDoan !== 'cho')) : undefined;
    if (cu) {
      cu.gui?.({ t: 'loi', loi: 'Bạn đã vào bàn này ở chỗ khác.', mat: true });
      cu.gui = gui;
      cu.ketNoi = true;
      if (cu.donDep) clearTimeout(cu.donDep);
      cu.donDep = null;
      this.trongTu = null;
      gui({ t: 'chao', toi: cu.id, the: cu.the, ma: this.ma });
      this.datHanChot();
      this.phat([]);
      return cu.id;
    }
    // Ván vừa xong thì bạn đến muộn được ngồi vào chờ ván sau.
    if (this.giaiDoan !== 'cho' && this.giaiDoan !== 'het') throw new LoiLuat('Bàn này đang chơi dở. Chờ ván sau nhé.');
    if (!this.conCho()) throw new LoiLuat('Bàn đã đủ 5 người.');
    if (this.nguoi.length >= TOI_DA) this.roi(this.nguoi.find((x) => !x.ketNoi)!.id);
    const n = this.them({ ...hoSo, ten: this.tenRieng(hoSo.ten) }, false, gui);
    this.trongTu = null;
    gui({ t: 'chao', toi: n.id, the: n.the, ma: this.ma });
    this.phat([]);
    return n.id;
  }

  /** Người vắng mặt nhường ghế cho người mới tới. */
  private conCho = () => this.nguoi.length < TOI_DA || this.nguoi.some((x) => !x.ketNoi);

  private them(hoSo: HoSo, may: boolean, gui: Nguoi['gui']): Nguoi {
    const n: Nguoi = { ...hoSo, id: randomBytes(6).toString('hex'), the: randomBytes(18).toString('base64url'), may, ketNoi: true, gui, biet: [], donDep: null, daNoi: [] };
    this.nguoi.push(n);
    return n;
  }

  private tenRieng(ten: string, tru?: string): string {
    const co = (t: string) => this.nguoi.some((n) => n.id !== tru && n.ten === t);
    if (!co(ten)) return ten;
    for (let i = 2; ; i++) if (!co(`${ten} ${i}`)) return `${ten} ${i}`;
  }

  /** `gui` là đường gửi của kết nối vừa đứt; nếu người này đã nối lại bằng đường khác thì thôi. */
  matKetNoi(id: string, gui: Nguoi['gui']): void {
    const n = this.tim(id);
    if (!n || n.gui !== gui) return;
    n.ketNoi = false;
    n.gui = null;
    if (this.giaiDoan === 'cho') n.donDep = this.hen(() => this.roi(id), DON_PHONG_CHO_MS);
    if (!this.nguoi.some((x) => !x.may && x.ketNoi)) this.trongTu = Date.now();
    this.xetBoQua();
    this.datHanChot();
    // Cả bàn đang chờ đúng người vừa rớt mạng thì chỉ chờ thêm một lát.
    if (this.giaiDoan === 'choi' && this.tran?.nhip()?.cho === id) this.datHanTro(Math.min(MAT_KET_NOI_MS, this.hanChot! - Date.now()));
    this.phat([]);
    this.xetBoBoc();
    this.xetChonDu();
  }

  roi(id: string): void {
    const n = this.tim(id);
    if (!n) return;
    if (n.donDep) clearTimeout(n.donDep);
    n.gui = null;
    n.ketNoi = false;
    const dangChoi = this.giaiDoan === 'choi';
    if (dangChoi && this.tran) this.chayTro((t) => t.roi(id));
    else if (dangChoi) this.chay(() => roiVan(this.van!, id, this.rng));
    else this.nguoi = this.nguoi.filter((x) => x.id !== id);
    if (!this.nguoi.some((x) => !x.may && x.ketNoi)) this.trongTu = Date.now();
    if ((this.giaiDoan === 'ra_mat' || this.giaiDoan === 'luat') && this.nguoi.length < TOI_THIEU) {
      this.veCho();
      for (const x of this.nguoi) x.gui?.({ t: 'loi', loi: `${n.ten} bỏ về, không đủ ${TOI_THIEU} người. Mời thêm nhé.` });
      return;
    }
    this.xetBoQua();
    this.phat([]);
  }

  /** Hẹn giờ của riêng bàn này. Bàn hỏng thì chỉ bàn này đóng, các bàn khác vẫn chơi. */
  private hen(viec: () => void, ms: number): NodeJS.Timeout {
    return setTimeout(() => {
      try {
        viec();
      } catch (e) {
        console.error(`Bàn ${this.ma} hỏng`, e);
        this.dong('Bàn này gặp trục trặc nên phải đóng. Mở bàn mới giúp nhé.');
      }
    }, ms);
  }
  dong(loi: string): void {
    this.huy();
    for (const n of this.nguoi) n.gui?.({ t: 'loi', loi, mat: true });
    this.nguoi = [];
  }

  huy(): void {
    this.dungDongHo();
    for (const n of this.nguoi) if (n.donDep) clearTimeout(n.donDep);
  }

  private tim = (id: string) => this.nguoi.find((n) => n.id === id);
  private get chuPhong(): string {
    return (this.nguoi.find((n) => !n.may && n.ketNoi) ?? this.nguoi.find((n) => !n.may) ?? this.nguoi[0])?.id ?? '';
  }

  // ---- Nhận lệnh ----

  nhan(id: string, m: LenMayChu): void {
    const n = this.tim(id);
    if (!n) return;
    const chiChuPhong = () => {
      if (this.chuPhong !== id) throw new LoiLuat('Chỉ chủ phòng làm được việc này.');
    };
    switch (m.t) {
      case 'ho_so':
        if (this.giaiDoan !== 'cho') throw new LoiLuat('Vào ván rồi, không đổi được nữa.');
        Object.assign(n, m.hoSo, { ten: this.tenRieng(m.hoSo.ten, id) });
        return this.phat([]);
      case 'them_may': {
        chiChuPhong();
        if (this.giaiDoan !== 'cho') throw new LoiLuat('Chỉ thêm được ở phòng chờ.');
        if (this.nguoi.length >= TOI_DA) throw new LoiLuat('Bàn đã đủ 5 người.');
        const phai = PHAI.find((p) => !this.nguoi.some((x) => x.phai === p)) ?? PHAI[randomInt(PHAI.length)]!;
        const { ten, gioi } = TEN_MAY.find((t) => !this.nguoi.some((x) => x.ten === t.ten)) ?? { ten: this.tenRieng('Người Máy'), gioi: 'nam' };
        this.them({ ten, phai, gioi: PHAI_CO_NU.includes(phai) ? gioi : 'nam', dang: randomInt(3), khauNgu: '' }, true, null);
        return this.phat([]);
      }
      case 'bot_may':
        chiChuPhong();
        if (this.giaiDoan !== 'cho') throw new LoiLuat('Chỉ bớt được ở phòng chờ.');
        this.nguoi = this.nguoi.filter((x) => !(x.may && x.id === m.id));
        return this.phat([]);
      case 'moi_ra': {
        chiChuPhong();
        if (this.giaiDoan !== 'cho') throw new LoiLuat('Chỉ mời ra được ở phòng chờ.');
        const x = this.tim(m.id);
        if (!x || x.may || x.id === id) return;
        this.daMoiRa.add(x.the);
        x.gui?.({ t: 'loi', loi: 'Chủ bàn đã mời bạn ra khỏi bàn này.', mat: true });
        return this.roi(x.id);
      }
      case 'dat_kin':
        chiChuPhong();
        this.kin = m.kin === true;
        return this.phat([]);
      case 'dat_che_do':
        chiChuPhong();
        if (this.giaiDoan !== 'cho') throw new LoiLuat('Chỉ đổi được ở phòng chờ.');
        this.cheDo = CHE_DO.find((c) => c === m.cheDo) ?? this.cheDo;
        return this.phat([]);
      case 'bat_dau':
        chiChuPhong();
        if (this.giaiDoan !== 'cho') return;
        if (this.nguoi.filter((x) => x.ketNoi).length < TOI_THIEU) throw new LoiLuat('Cần ít nhất 3 người đang có mặt.');
        for (const x of this.nguoi.filter((x) => !x.ketNoi)) this.roi(x.id);
        return this.sangCanh('ra_mat', this.nguoi.length * RA_MAT_MOI_NGUOI_MS + (O_BAN_TRA[this.cheDo] ? NHAP_TIEC_MS : 0));
      case 'bo_qua_canh':
        this.daBoQua.add(id);
        this.phat([]);
        return this.xetBoQua();
      case 'hd':
        if (this.giaiDoan !== 'choi' || !this.van) throw new LoiLuat('Ván chưa bắt đầu.');
        if (Date.now() < this.khoaDen) throw new LoiLuat('Khoan, để diễn xong đã.');
        return this.lam(id, m.hd);
      case 'tro':
        if (this.giaiDoan !== 'choi' || !this.tran) throw new LoiLuat('Trận chưa bắt đầu.');
        return this.chayTro((t) => t.lam(id, m.hd));
      case 'choi_lai':
        chiChuPhong();
        if (this.giaiDoan !== 'het') return;
        this.nguoi = this.nguoi.filter((x) => x.ketNoi);
        if (this.nguoi.length < TOI_THIEU) {
          this.veCho();
          throw new LoiLuat('Không đủ 3 người, mời thêm rồi chơi tiếp.');
        }
        return this.vaoVan();
      case 've_phong':
        chiChuPhong();
        if (this.giaiDoan === 'het') this.veCho();
        return;
      case 'chat': {
        const chu = docChat(m.chu);
        if (!chu) return;
        const gio = Date.now();
        n.daNoi = n.daNoi.filter((l) => gio - l < CHAT_KHOANG_MS);
        if (n.daNoi.length >= CHAT_NHIEU_NHAT) throw new LoiLuat('Nói chậm thôi, để người khác còn chen vào.');
        n.daNoi.push(gio);
        for (const x of this.nguoi) x.gui?.({ t: 'chat', ai: id, chu });
        return;
      }
      case 'roi':
        return this.roi(id);
      case 'tao':
      case 'vao':
        throw new LoiLuat('Bạn đang ngồi ở một bàn rồi.');
    }
  }

  // ---- Giai đoạn ----

  private veCho(): void {
    this.dungDongHo();
    this.giaiDoan = 'cho';
    this.van = null;
    this.tran = null;
    this.nguoi = this.nguoi.filter((x) => x.ketNoi);
    this.phat([]);
  }

  private sangCanh(gd: 'ra_mat' | 'luat', dai: number): void {
    this.dungDongHo();
    this.giaiDoan = gd;
    this.daBoQua.clear();
    this.khoaDen = 0;
    this.hanChot = Date.now() + dai;
    this.dongHo = this.hen(() => this.hetCanh(), dai);
    this.phat([]);
  }

  private hetCanh(): void {
    if (this.giaiDoan === 'ra_mat') this.sangCanh('luat', this.cheDo === 'bai' ? LUAT_MS : TRO[this.cheDo].luatMs);
    else if (this.giaiDoan === 'luat') this.vaoVan();
    else if (this.giaiDoan === 'choi' && this.tran) this.chayTro((t) => t.hetGio());
    else if (this.giaiDoan === 'choi' && Date.now() < this.khoaDen) {
      this.khoaDen = Date.now();
      this.datHanChot();
      this.phat([]);
      this.goiMay();
    }
  }

  /** Bỏ qua khi mọi người đang kết nối đều đồng ý. Người rớt mạng không giữ chân cả bàn. */
  private xetBoQua(): void {
    const dangCanh = this.giaiDoan === 'ra_mat' || this.giaiDoan === 'luat' || (this.giaiDoan === 'choi' && Date.now() < this.khoaDen);
    if (!dangCanh) return;
    const can = this.nguoi.filter((n) => !n.may && n.ketNoi);
    if (can.length > 0 && can.every((n) => this.daBoQua.has(n.id))) this.hetCanh();
  }

  private vaoVan(): void {
    if (this.cheDo !== 'bai') {
      this.dungDongHo();
      this.giaiDoan = 'choi';
      this.tran = moTran(this.cheDo, this.nguoi.map((n) => n.id), this.rng);
      return this.sauTro();
    }
    const { van, suKien } = taoVan(this.nguoi.map((n) => n.id), this.rng);
    this.dungDongHo();
    this.giaiDoan = 'choi';
    this.van = van;
    for (const n of this.nguoi) n.biet = [];
    this.soLanRa = 0;
    this.sauSuKien(suKien);
  }

  // ---- Trong ván ----

  private lam(id: string, hd: HanhDong): void {
    this.chay(() => hanhDong(this.van!, id, hd, this.rng));
  }

  private chay(viec: () => SuKien[]): void {
    this.sauSuKien(viec());
    this.xetBoBoc();
  }

  private sauSuKien(sk: SuKien[]): void {
    this.ghiNho(sk);
    if (sk.length > 0) {
      this.daBoQua.clear();
      this.khoaDen = Date.now() + tongThoiLuong(sk);
    }
    if (this.van?.pha.k === 'het') this.giaiDoan = 'het';
    this.datHanChot(sk.length > 0);
    this.phat(sk);
    this.goiMay();
  }

  /** Mọi người còn sống đều đã bỏ qua thì chiêu có tác dụng luôn. */
  private xetBoBoc(): void {
    const pha = this.van?.pha;
    if (this.giaiDoan !== 'choi' || pha?.k !== 'cho_boc') return;
    const can = this.van!.nguoi.filter((n) => n.song && n.id !== this.van!.luot && this.tim(n.id)?.ketNoi);
    if (can.length > 0 && can.every((n) => pha.daBo.includes(n.id))) this.sauSuKien(khongAiBoc(this.van!, this.rng));
  }

  private datHanChot(lamMoi = false): void {
    if (this.giaiDoan !== 'choi' || !this.van) {
      if (this.giaiDoan === 'het') this.dungDongHo();
      return;
    }
    const pha = this.van.pha;
    if (pha.k === 'het') return;
    const batDau = Math.max(Date.now(), this.khoaDen);
    const ai = pha.k === 'nhet' ? pha.nguoi : this.van.luot;
    const moi = lamMoi || this.hanChot === null;
    // Người khác rớt mạng hay quay lại không được làm dài thêm hạn của lượt này.
    this.hanDu = Math.min(moi ? Infinity : this.hanDu, batDau + (pha.k === 'cho_boc' ? CHO_BOC_MS : pha.k === 'nhet' ? NHET_MS : LUOT_MS));
    const vang = pha.k !== 'cho_boc' && !this.tim(ai)?.ketNoi;
    this.hanChot = vang ? Math.min(moi ? Infinity : this.hanChot!, this.hanDu, batDau + MAT_KET_NOI_MS) : this.hanDu;
    if (this.dongHo) clearTimeout(this.dongHo);
    this.dongHo = this.hen(() => this.hetGio(), Math.max(0, this.hanChot - Date.now()));
  }

  private hetGio(): void {
    const van = this.van;
    if (!van || this.giaiDoan !== 'choi') return;
    const pha = van.pha;
    if (pha.k === 'cho_boc') this.chay(() => khongAiBoc(van, this.rng));
    else if (pha.k === 'nhet') this.lam(pha.nguoi, { k: 'nhet', viTri: Math.floor(this.rng() * (van.chong.length + 1)) });
    else if (pha.k === 'ra_chieu') this.lam(van.luot, { k: 'luyen' });
  }

  // ---- Các trò ngoài đánh bài ----

  /** `viec` trả về false là không có gì thay đổi. */
  private chayTro(viec: (t: Tran) => void | false): void {
    const t = this.tran!;
    const truoc = t.pha();
    if (viec(t) === false) return;
    // Có người chọn xong mà bước chưa đổi thì đồng hồ vẫn chạy tiếp như cũ.
    if (t.pha() === truoc) this.phat([]);
    else this.sauTro();
    this.xetChonDu();
  }

  /** Vừa sang bước mới: đặt lại đồng hồ và gọi người máy. */
  private sauTro(): void {
    const t = this.tran!;
    this.dungDongHo();
    this.daBoQua.clear();
    this.khoaDen = 0;
    const nhip = t.nhip();
    if (!nhip) this.giaiDoan = 'het';
    else {
      this.datHanTro(nhip.cho && !this.tim(nhip.cho)?.ketNoi ? Math.min(nhip.ms, MAT_KET_NOI_MS) : nhip.ms);
      if (nhip.dien) this.khoaDen = this.hanChot!;
    }
    this.phat([]);
    // Nước đi chỉ nghĩ ra lúc tới giờ, vì trong lúc chờ có thể có người bỏ về.
    for (const n of this.nguoi) if (n.may) this.dongHoMay.push(this.hen(() => this.chayTro((x) => x.may(n.id) && undefined), 1200 + this.rng() * 2300));
  }
  private datHanTro(ms: number): void {
    if (this.dongHo) clearTimeout(this.dongHo);
    this.hanChot = Date.now() + ms;
    this.dongHo = this.hen(() => this.chayTro((t) => t.hetGio()), ms);
  }

  private xetChonDu(): void {
    if (this.giaiDoan === 'choi' && this.tran?.chonDu((id) => this.tim(id)?.ketNoi === true)) this.chayTro((t) => t.hetGio());
  }

  // ---- Người máy ----

  private ghiNho(sk: SuKien[]): void {
    for (const s of sk) {
      if (s.k === 'luot') this.soLanRa = 0;
      if (s.k === 'ra_chieu') this.soLanRa++;
      if (s.k === 'liec' && s.la) {
        const n = this.tim(s.nguoi);
        if (n?.may) n.biet = s.la.map((l) => l.loai);
      }
      if (s.k === 'tron' || s.k === 'nhet_xong') for (const n of this.nguoi) n.biet = [];
      if (s.k === 'rut' || s.k === 'trung_no') for (const n of this.nguoi) n.biet.shift();
    }
  }

  private goiMay(): void {
    for (const t of this.dongHoMay) clearTimeout(t);
    this.dongHoMay = [];
    if (this.giaiDoan !== 'choi' || !this.van) return;
    const cho = Math.max(0, this.khoaDen - Date.now());
    for (const n of this.nguoi) {
      if (!n.may || !this.van.nguoi.find((x) => x.id === n.id)?.song) continue;
      const hd = botNghi(nhinVan(this.van, n.id), n.biet, this.soLanRa, this.rng);
      if (hd) this.dongHoMay.push(this.hen(() => this.lam(n.id, hd), cho + (this.van.pha.k === 'cho_boc' ? 700 + this.rng() * 1600 : 900 + this.rng() * 2200)));
    }
  }

  // ---- Gửi ----

  private dungDongHo(): void {
    if (this.dongHo) clearTimeout(this.dongHo);
    this.dongHo = null;
    this.hanChot = null;
    for (const t of this.dongHoMay) clearTimeout(t);
    this.dongHoMay = [];
  }

  nhin(): PhongNhin {
    return {
      ma: this.ma,
      giaiDoan: this.giaiDoan,
      chuPhong: this.chuPhong,
      kin: this.kin,
      cheDo: this.cheDo,
      thanhVien: this.nguoi.map(({ id, ten, phai, gioi, dang, khauNgu, may, ketNoi }) => ({ id, ten, phai, gioi, dang, khauNgu, may, ketNoi })),
      daBoQua: [...this.daBoQua],
    };
  }

  /** Dòng của bàn này trong danh sách ở trang chủ; bàn kín hay không còn người thật nào có mặt thì không bày. */
  tomTat(): BanMo | null {
    if (this.kin || !this.nguoi.some((n) => !n.may && n.ketNoi)) return null;
    const nghi = this.giaiDoan === 'cho' || this.giaiDoan === 'het';
    return {
      ma: this.ma,
      chu: this.tim(this.chuPhong)!.ten,
      cheDo: this.cheDo,
      nguoi: this.nguoi.map(({ phai, gioi, may }) => ({ phai, gioi, may })),
      tinhTrang: !nghi ? 'dang_choi' : this.conCho() ? 'moi' : 'du',
    };
  }

  private phat(sk: SuKien[]): void {
    const phong = this.nhin();
    const gio = Date.now();
    for (const n of this.nguoi) {
      n.gui?.({
        t: 'cap_nhat',
        phong,
        van: this.van ? nhinVan(this.van, n.id) : null,
        tran: this.tran?.nhin(n.id) ?? null,
        suKien: sk.map((s) => nhinSuKien(s, n.id)),
        khoaMs: Math.max(0, this.khoaDen - gio),
        hanMs: this.hanChot === null ? null : Math.max(0, this.hanChot - gio),
      });
    }
  }
}
