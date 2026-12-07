// 첫 화면 컴포넌트. 지금은 인사말과 백엔드 연결 상태(아직 미연결)만 보여준다
export default function App() {
  const backendConnected = false;

  return (
    <main style={{ fontFamily: "sans-serif", padding: 32 }}>
      <h1>Hello stock-win</h1>
      <p>백엔드 연결: {backendConnected ? "연결됨" : "미연결"}</p>
    </main>
  );
}
