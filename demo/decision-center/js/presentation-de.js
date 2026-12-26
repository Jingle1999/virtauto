/* Presentation-only localization; original Decision Objects and codes are untouched. */
const de = document.documentElement.lang === 'de';
const words = {
  'Unknown / not assessed':'Unbekannt / nicht bewertet','No recommendation':'Keine Empfehlung',
  'Decision context & evidence':'Entscheidungskontext und Nachweise','Assumed analysis horizon:':'Angenommener Analysehorizont:',
  'min (conditional only; not a known restart time).':'Min. (nur bedingt; kein bekannter Wiederanlaufzeitpunkt).',
  '1 · Conditional simulation':'1 · Bedingte Simulation','Preferred among conditionally feasible states:':'Bevorzugter Zustand unter den bedingt machbaren Optionen:',
  'ALLOW here means synthetic scenario feasibility only.':'ALLOW bedeutet hier ausschließlich synthetische Machbarkeit des Szenarios.',
  'State':'Zustand','Energy (kWh)':'Energie (kWh)','Energy cost (EUR)':'Energiekosten (EUR)','Restart (min)':'Wiederanlauf (Min.)','Scenario feasibility':'Machbarkeit im Szenario',
  'Conditional energy saving vs READY:':'Bedingte Energieeinsparung gegenüber READY:','avoided energy cost only:':'nur vermiedene Energiekosten:',
  'Production impact cost and economic net benefit: unknown. No realised savings claimed.':'Kosten der Produktionsauswirkung und wirtschaftlicher Nettonutzen: unbekannt. Keine realisierten Einsparungen nachgewiesen.',
  '2 · Realtime governance (simulated)':'2 · Echtzeit-Governance (simuliert)','State-change gate:':'Prüfung der Zustandsänderung:','Baseline status:':'Status des Ausgangszustands:',
  'Model recommendation:':'Modellempfehlung:','No physical execution authorized. Human authorization required; this demo cannot provide it.':'Keine physische Ausführung freigegeben. Menschliche Autorisierung erforderlich; diese Demo kann sie nicht erteilen.',
  'Synthetic assumptions and hindsight horizon cannot authorize an operational switch':'Synthetische Annahmen und ein rückblickender Horizont können keine betriebliche Umschaltung autorisieren.',
  'Realtime status':'Echtzeitstatus','Constraint / evidence reasoning':'Begründung anhand von Randbedingungen und Nachweisen','Unchanged baseline under synthetic assumptions only.':'Unveränderter Ausgangszustand unter rein synthetischen Annahmen.',
  'Conditionally feasible under synthetic scenario assumptions only; no operational authorization':'Nur unter synthetischen Szenarioannahmen bedingt machbar; keine operative Freigabe',
  'Realtime gate: assumed evidence cannot authorize a physical state change':'Echtzeitprüfung: Angenommene Nachweise können keine physische Zustandsänderung autorisieren',
  'ECO requires 2 min to restart, but only 1 min of restart notice is assumed':'ECO benötigt 2 Min. Wiederanlaufzeit, angenommen ist nur 1 Min. Vorwarnzeit',
  'DEEP_ECO requires 8 min to restart, but only 1 min of restart notice is assumed':'DEEP_ECO benötigt 8 Min. Wiederanlaufzeit, angenommen ist nur 1 Min. Vorwarnzeit',
  'thermal permission is UNKNOWN':'thermische Freigabe ist UNKNOWN (unbekannt)','Guaranteed restart notice is UNKNOWN':'Garantierte Wiederanlaufvorwarnzeit ist UNKNOWN (unbekannt)',
  'Decision Object provenance':'Herkunft des Entscheidungsobjekts','Show raw JSON':'Unveränderte JSON-Quelldaten anzeigen','Loading precomputed scenario…':'Vorberechnetes Szenario wird geladen…','Precomputed scenario loaded.':'Vorberechnetes Szenario geladen.','Scenario unavailable:':'Szenario nicht verfügbar:','Unknown scenario':'Unbekanntes Szenario','Unexpected or non-synthetic Decision Object':'Unerwartetes oder nicht synthetisches Entscheidungsobjekt',
  'No information available.':'Keine Informationen verfügbar.','This Decision Object currently contains no separate option list.':'Dieses Entscheidungsobjekt enthält keine separate Optionsliste.',
  'No additional explanation available.':'Keine weitere Erklärung verfügbar.','Industrial Decision':'Industrielle Entscheidung','A governed industrial decision generated from operational context.':'Kontrollierte industrielle Entscheidung aus dem betrieblichen Kontext.',
  'Priority':'Priorität','Domain':'Domäne','Severity':'Schweregrad','Operational signal':'Betriebssignal','No recommendation explanation available.':'Keine Empfehlungsbegründung verfügbar.',
  'Score':'Bewertung','Confidence':'Vertrauensniveau','Mode':'Modus','Detected at':'Erkannt am','Valid until':'Gültig bis','Site':'Standort','Area':'Bereich','Line':'Linie','Stations':'Stationen',
  'Maximum power':'Maximale Leistung','Threshold':'Grenzwert','Excess':'Überschreitung','Execution mode':'Ausführungsmodus','Verdict':'Prüfergebnis','Autonomous execution allowed':'Autonome Ausführung zulässig',
  'Decision owner':'Entscheidungsverantwortung','Required approvals':'Erforderliche Freigaben','Required reviews':'Erforderliche Prüfungen','Veto roles':'Vetoberechtigte','Conditions':'Bedingungen',
  'Production Manager':'Produktionsleitung','Energy Manager':'Energiemanagement','Quality Manager':'Qualitätsmanagement',
  'Actual operational flexibility must be confirmed by the Production Manager.':'Die Produktionsleitung muss die tatsächliche betriebliche Flexibilität bestätigen.',
  'The peak-load exposure remains unchanged.':'Die Belastung durch Lastspitzen bleibt unverändert.',
  'The Production Manager confirms that AUX_03 is operationally deferrable.':'Die Produktionsleitung bestätigt, dass AUX_03 betrieblich verschoben werden darf.',
  'No active quality restriction prevents the load shift.':'Keine aktive Qualitätsbeschränkung verhindert die Lastverschiebung.',
  'peak_reduction_kw':'Lastspitzenreduktion (kW)','remaining_excess_kw':'Verbleibende Überschreitung (kW)','expected_delay_minutes':'Erwartete Verzögerung (Min.)','expected_oee_change_pct':'Erwartete OEE-Änderung (%)',
  'Open this page through the local HTTP server, not directly as a file.':'Öffnen Sie diese Seite über den lokalen HTTP-Server, nicht direkt als Datei.',
  'Decision Object could not be loaded':'Entscheidungsobjekt konnte nicht geladen werden',
  'stop_confirmed':'Stillstand bestätigt','welding_active':'Schweißprozess aktiv','guaranteed_restart_notice_min':'Garantierte Wiederanlaufvorwarnzeit (Min.)','thermal_permission':'Thermische Freigabe','state_approval':'Zustandsfreigabe','energy_price_eur_per_kwh':'Energiepreis (€/kWh)'
};
const keys=Object.keys(words).sort((a,b)=>b.length-a.length);
export function translate(value) {
  const str=String(value);
  if(!de)return str;
  if(Object.hasOwn(words,str))return words[str];
  // Long, natural-language phrases only, or keys at the start of a displayed label.
  return keys.reduce((s,k)=>k.length>12?s.replaceAll(k,words[k]):s.startsWith(k+':')?words[k]+s.slice(k.length):s,str);
}
