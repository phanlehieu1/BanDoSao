const placeholders = [
  {
    title: "Thông tin sinh",
    description: "Biểu mẫu nhập ngày, giờ và nơi sinh sẽ được bổ sung tại đây.",
  },
  {
    title: "Lá số",
    description: "Vòng tròn bản đồ sao sẽ hiển thị tại đây.",
  },
  {
    title: "Luận giải",
    description: "Các phần luận giải tiếng Việt sẽ hiển thị tại đây.",
  },
];

function App() {
  return (
    <main className="mx-auto min-h-screen max-w-6xl px-6 py-12">
      <header className="mb-10">
        <p className="mb-3 text-sm font-semibold uppercase tracking-[0.3em] text-amber-300">
          Chiêm tinh cá nhân
        </p>
        <h1 className="text-4xl font-bold text-white">Bản Đồ Sao</h1>
        <p className="mt-4 max-w-2xl text-slate-300">
          Khung ứng dụng đã sẵn sàng cho biểu mẫu, lá số và phần luận giải.
        </p>
      </header>

      <section className="grid gap-5 md:grid-cols-3">
        {placeholders.map((placeholder) => (
          <article
            className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6"
            key={placeholder.title}
          >
            <h2 className="text-xl font-semibold text-amber-200">
              {placeholder.title}
            </h2>
            <p className="mt-3 text-sm leading-6 text-slate-400">
              {placeholder.description}
            </p>
          </article>
        ))}
      </section>
    </main>
  );
}

export default App;
