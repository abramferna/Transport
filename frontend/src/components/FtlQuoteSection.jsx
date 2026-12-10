import { useState } from "react";
import { ArrowRightIcon, CheckCircleIcon, TruckIcon } from "@phosphor-icons/react";
import { api } from "@/lib/api";
import { fieldClass, Label, requestError } from "@/components/PalletShipmentLine";

const FIELDS = [
  { name: "origen", label: "Municipio o código postal de recogida", required: true, maxLength: 160 },
  { name: "destino", label: "Municipio o código postal de entrega", required: true, maxLength: 160 },
  { name: "fecha_preferida", label: "Fecha de recogida", type: "date" },
  { name: "mercancia", label: "Tipo de mercancía", required: true, maxLength: 160 },
  { name: "peso_kg", label: "Peso total (kg)", type: "number", min: "0.01", max: "100000", step: "0.01", required: true },
  { name: "volumen_m3", label: "Volumen total (m³)", type: "number", min: "0.01", max: "500", step: "0.01" },
  { name: "nombre", label: "Nombre y apellidos", autoComplete: "name", required: true, maxLength: 160 },
  { name: "empresa", label: "Empresa", autoComplete: "organization", maxLength: 160 },
  { name: "email", label: "Correo electrónico", type: "email", autoComplete: "email", required: true, maxLength: 254 },
  { name: "telefono", label: "Teléfono", type: "tel", autoComplete: "tel", required: true, minLength: 8, maxLength: 40 },
];

export default function FtlQuoteSection() {
  const [reference, setReference] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const submit = async (event) => {
    event.preventDefault();
    if (submitting) return;
    const form = Object.fromEntries(new FormData(event.currentTarget));
    setSubmitting(true);
    setError("");
    try {
      const { data } = await api.post("/ftl-quotes", {
        ...form,
        peso_kg: Number(form.peso_kg),
        volumen_m3: form.volumen_m3 ? Number(form.volumen_m3) : null,
        consent: form.consent === "on",
      });
      setReference(data.reference);
    } catch (requestFailure) {
      setError(requestError(requestFailure, "No se pudo enviar la solicitud. Inténtalo de nuevo."));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section id="ftl" className="scroll-mt-24 bg-[#f7f9fa] py-10 lg:py-14" aria-labelledby="ftl-heading">
      <div className="mx-auto grid max-w-[1240px] gap-8 px-4 sm:px-6 lg:grid-cols-[minmax(0,320px)_1fr] lg:px-8">
        <div>
          <TruckIcon size={28} className="mb-4 text-[#087a98]" aria-hidden="true" />
          <h2 id="ftl-heading" className="text-3xl font-black tracking-tight text-[#082c3a] sm:text-4xl">
            Carga completa (FTL)
          </h2>
          <p className="mt-3 text-xl font-black text-[#082c3a]">Desde 140 €</p>
          <p className="mt-3 max-w-xs text-sm leading-relaxed text-[#5c7079]">
            Camión dedicado para tu mercancía. Cuéntanos la ruta y la carga para que podamos confirmar el precio y la disponibilidad.
          </p>
        </div>

        {reference ? (
          <div className="self-start border border-slate-200 bg-white p-5 sm:p-7" role="status">
            <CheckCircleIcon size={24} className="mb-3 text-[#087a98]" aria-hidden="true" />
            <h3 className="text-lg font-black text-[#082c3a]">Solicitud FTL recibida</h3>
            <p className="mt-2 text-sm text-[#5c7079]">Tu referencia es <strong>{reference}</strong>. Te contactaremos para confirmar el presupuesto.</p>
          </div>
        ) : (
          <form onSubmit={submit} className="border border-slate-200 bg-white p-5 sm:p-7" aria-label="Solicitud de presupuesto FTL">
            <div className="grid gap-4 sm:grid-cols-2">
              {FIELDS.map(({ name, label, ...input }) => (
                <div key={name}>
                  <Label htmlFor={`ftl-${name}`}>{label}{input.required ? " *" : ""}</Label>
                  <input id={`ftl-${name}`} name={name} className={fieldClass} {...input} />
                </div>
              ))}
              <div className="sm:col-span-2">
                <Label htmlFor="ftl-comentarios">Palés, medidas o necesidades de carga</Label>
                <textarea id="ftl-comentarios" name="comentarios" rows={3} maxLength={1500} className={`${fieldClass} h-auto py-3`} />
              </div>
            </div>
            <label className="mt-5 flex items-start gap-2 text-sm leading-relaxed text-[#5c7079]">
              <input name="consent" type="checkbox" required className="mt-1 accent-[#087a98]" />
              <span>Autorizo el uso de mis datos para tramitar la solicitud. Consulta la <a href="/privacidad" className="underline">política de privacidad</a>.</span>
            </label>
            {error && <p className="mt-3 text-sm font-semibold text-red-800" role="alert">{error}</p>}
            <button type="submit" disabled={submitting} className="mt-5 inline-flex min-h-11 items-center gap-2 bg-[#082c3a] px-4 text-sm font-bold text-white hover:bg-[#135268] disabled:opacity-60">
              {submitting ? "Enviando…" : "Solicitar presupuesto FTL"}
              <ArrowRightIcon size={17} aria-hidden="true" />
            </button>
          </form>
        )}
      </div>
    </section>
  );
}
