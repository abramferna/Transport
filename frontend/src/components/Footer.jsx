import { EnvelopeIcon, PhoneIcon, MapPinIcon } from "@phosphor-icons/react";
import { Link } from "react-router-dom";
import { Logo } from "@/components/Logo";

export const Footer = () => (
  <footer className="bg-[#012030] text-slate-300" data-testid="main-footer">
    <div className="max-w-7xl mx-auto px-5 lg:px-8 py-16">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-10">
        <div className="col-span-2">
          <div className="flex items-center gap-2.5 mb-5">
            <Logo size={36} />
            <div>
              <div className="font-display font-black tracking-tighter text-white text-lg leading-none">ViaNordTrans</div>
              <div className="text-[10px] tracking-[0.2em] uppercase text-slate-500 font-bold mt-1">Girona · Barcelona · Jonquera</div>
            </div>
          </div>
          <p className="text-sm text-slate-400 max-w-md">ViaNordTrans. Transporte de mercancías especializado en el corredor norte de Catalunya: Girona, Barcelona y La Jonquera. Cargas semanales para profesionales y servicios puntuales paletizados con flota propia.</p>
        </div>

        <div>
          <div className="label-eyebrow text-slate-500 mb-4">Plataforma</div>
          <ul className="space-y-2.5 text-sm">
            <li><a href="/#calculadora" className="hover:text-[#FBBF24] transition-colors">Preparar envío</a></li>
            <li><a href="/#zonas" className="hover:text-[#FBBF24] transition-colors">Zonas y tarifas</a></li>
            <li><a href="/transporte-palets-girona-barcelona" className="hover:text-[#FBBF24] transition-colors">Ruta Girona–Barcelona</a></li>
            <li><a href="/#flota" className="hover:text-[#FBBF24] transition-colors">Flota</a></li>
            <li><Link to="/seguimiento" className="hover:text-[#FBBF24] transition-colors">Seguimiento</Link></li>
            <li><Link to="/admin" className="hover:text-[#FBBF24] transition-colors">Panel admin</Link></li>
          </ul>
        </div>

        <div>
          <div className="label-eyebrow text-slate-500 mb-4">Contacto</div>
          <ul className="space-y-2.5 text-sm">
            <li className="flex items-center gap-2"><PhoneIcon size={14} /> +34 609 928 719</li>
            <li className="flex items-center gap-2"><EnvelopeIcon size={14} /> info@vianordtrans.es</li>
            <li className="flex items-center gap-2"><MapPinIcon size={14} /> Girona · Barcelona</li>
          </ul>
        </div>
      </div>

      <div className="border-t border-white/10 mt-12 pt-6 flex flex-wrap items-center justify-between gap-3 text-xs text-slate-500">
        <div>© {new Date().getFullYear()} ViaNordTrans. Todos los derechos reservados.</div>
        <div className="flex flex-wrap gap-4">
          <Link to="/aviso-legal" className="hover:text-[#FBBF24] transition-colors">Aviso legal</Link>
          <Link to="/privacidad" className="hover:text-[#FBBF24] transition-colors">Privacidad</Link>
          <Link to="/cookies" className="hover:text-[#FBBF24] transition-colors">Cookies</Link>
        </div>
      </div>
    </div>
  </footer>
);

export default Footer;
