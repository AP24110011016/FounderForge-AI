import { PolarAngleAxis, PolarGrid, PolarRadiusAxis, Radar, RadarChart as RC, ResponsiveContainer } from "recharts";

export default function RadarChart({ dimensions }) {
  const data = dimensions.map((d) => ({ name: d.name, score: d.score }));
  return (
    <div className="radar" style={{ height: 300 }}>
      <ResponsiveContainer width="100%" height="100%">
        <RC data={data} outerRadius="70%">
          <PolarGrid stroke="#D5DEE4" />
          <PolarAngleAxis dataKey="name" tick={{ fontSize: 12, fill: "#5A6B78" }} />
          <PolarRadiusAxis domain={[0, 100]} tick={false} axisLine={false} />
          <Radar dataKey="score" stroke="#1F5F8B" fill="#1F5F8B" fillOpacity={0.25} />
        </RC>
      </ResponsiveContainer>
    </div>
  );
}
