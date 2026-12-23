// Átomo Icon del Figma: íconos de Lucide de 24×24, trazo 2 y extremos redondeados.
import {
  Activity,
  Armchair,
  ArrowRight,
  BatteryCharging,
  Bell,
  Bus,
  BusFront,
  Calendar,
  Camera,
  ChartColumn,
  Check,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  CircleCheck,
  CircleDot,
  Clock,
  Cpu,
  Crosshair,
  Download,
  Ellipsis,
  Eye,
  FileText,
  Filter,
  Flag,
  Footprints,
  Fuel,
  Gauge,
  History,
  House,
  IdCard,
  Layers,
  LayoutDashboard,
  LocateFixed,
  Lock,
  LogOut,
  Mail,
  Map,
  MapPin,
  Megaphone,
  Moon,
  Navigation,
  Navigation2,
  OctagonAlert,
  Pencil,
  Phone,
  Play,
  Plus,
  Power,
  QrCode,
  Radio,
  Route,
  ScanLine,
  Search,
  Settings,
  ShieldAlert,
  ShieldCheck,
  Signal,
  Siren,
  SlidersHorizontal,
  Sparkles,
  Square,
  Star,
  Sun,
  Thermometer,
  Ticket,
  Timer,
  Trash2,
  TrendingUp,
  TriangleAlert,
  User,
  UserCheck,
  UserPlus,
  UserX,
  Users,
  Wifi,
  WifiOff,
  Wrench,
  X,
  Zap,
} from 'lucide-react-native';

import { useTheme } from '@shared/theme';

// Nombre del Figma (kebab-case) → componente de Lucide. Mismo orden que en el Figma.
const iconMap = {
  bus: Bus,
  'bus-front': BusFront,
  map: Map,
  'map-pin': MapPin,
  navigation: Navigation,
  'navigation-2': Navigation2,
  route: Route,
  clock: Clock,
  bell: Bell,
  user: User,
  users: Users,
  settings: Settings,
  'log-out': LogOut,
  'chevron-left': ChevronLeft,
  'chevron-right': ChevronRight,
  'chevron-down': ChevronDown,
  search: Search,
  plus: Plus,
  x: X,
  check: Check,
  'circle-check': CircleCheck,
  'triangle-alert': TriangleAlert,
  'shield-check': ShieldCheck,
  'shield-alert': ShieldAlert,
  star: Star,
  zap: Zap,
  gauge: Gauge,
  wifi: Wifi,
  'wifi-off': WifiOff,
  camera: Camera,
  cpu: Cpu,
  radio: Radio,
  thermometer: Thermometer,
  fuel: Fuel,
  'qr-code': QrCode,
  'scan-line': ScanLine,
  ticket: Ticket,
  calendar: Calendar,
  history: History,
  'layout-dashboard': LayoutDashboard,
  'chart-column': ChartColumn,
  'trending-up': TrendingUp,
  filter: Filter,
  phone: Phone,
  mail: Mail,
  lock: Lock,
  eye: Eye,
  moon: Moon,
  sun: Sun,
  'sliders-horizontal': SlidersHorizontal,
  power: Power,
  play: Play,
  square: Square,
  siren: Siren,
  'locate-fixed': LocateFixed,
  layers: Layers,
  'id-card': IdCard,
  megaphone: Megaphone,
  house: House,
  'arrow-right': ArrowRight,
  ellipsis: Ellipsis,
  'user-plus': UserPlus,
  footprints: Footprints,
  armchair: Armchair,
  activity: Activity,
  'battery-charging': BatteryCharging,
  signal: Signal,
  flag: Flag,
  'file-text': FileText,
  download: Download,
  pencil: Pencil,
  'trash-2': Trash2,
  sparkles: Sparkles,
  crosshair: Crosshair,
  'circle-dot': CircleDot,
  timer: Timer,
  'user-check': UserCheck,
  'user-x': UserX,
  'octagon-alert': OctagonAlert,
  wrench: Wrench,
} as const;

export type IconName = keyof typeof iconMap;

export type IconProps = {
  name: IconName;
  /** Lado en px. Por defecto 24. */
  size?: number;
  /** Por defecto, el color de texto principal del tema. */
  color?: string;
  /** Grosor del trazo. Por defecto 2. */
  strokeWidth?: number;
  /** Relleno del ícono, por ejemplo una estrella llena. Sin relleno si no se pasa. */
  fill?: string;
  /** Si se pasa, el lector de pantalla anuncia el ícono; si no, es decorativo. */
  accessibilityLabel?: string;
};

export function Icon({ name, size = 24, color, strokeWidth = 2, fill, accessibilityLabel }: IconProps) {
  const { colors } = useTheme();
  const LucideIcon = iconMap[name];

  // Decorativo por defecto: oculto para el lector de pantalla.
  const a11y = accessibilityLabel
    ? { accessible: true, accessibilityRole: 'image' as const, accessibilityLabel }
    : { accessibilityElementsHidden: true, importantForAccessibility: 'no-hide-descendants' as const };

  return (
    <LucideIcon
      size={size}
      color={color ?? colors.text.primary}
      strokeWidth={strokeWidth}
      // Solo si llega: pasar fill={undefined} quitaría el relleno 'none' que Lucide pone por defecto.
      {...(fill && { fill })}
      {...a11y}
    />
  );
}
