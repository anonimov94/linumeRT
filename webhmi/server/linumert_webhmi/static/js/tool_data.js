// Model-Author: Claude. Sesja 034: opis narzędzia z ToolDB w dialogu ręcznego M6.
const TYPES = {
  flat: ["Frez palcowy", "Flat end mill"], ball: ["Frez kulowy", "Ball end mill"],
  bull: ["Frez torusowy", "Bull nose end mill"], tslot: ["Frez teowy", "T-slot cutter"],
  lollipop: ["Frez lizakowy", "Lollipop cutter"], chamfer: ["Fazownik", "Chamfer mill"],
  drill_118: ["Wiertło 118°/120°", "118°/120° drill"], drill_angle: ["Wiertło z kątem", "Angle drill"],
  face_mill: ["Głowica frezarska", "Face mill"], tap: ["Gwintownik", "Tap"],
  special_stl: ["Specjalne (STL)", "Special (STL)"],
};

const number = (value) => typeof value === "number" ? value.toFixed(4) + " mm" : "—";

export function toolDataText(info) {
  if (info.status === "missing") return ["Brak narzędzia w bazie.", "Tool not found in the database."];
  if (info.status !== "ok") return ["Nie można odczytać bazy narzędzi.", "Cannot read the tool database."];
  const type = TYPES[info.type] ?? ["—", "—"];
  const values = "D " + number(info.d) + " · L " + number(info.l);
  const polish = values.replace(/(\d)\.(\d)/g, "$1,$2");
  const description = info.description || "—";
  return [
    "Typ: " + type[0] + " · " + polish + " · Opis: " + description,
    "Type: " + type[1] + " · " + values + " · Description: " + description,
  ];
}
