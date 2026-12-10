export function DashboardSkeleton() {
  return (
    <div className="mx-auto max-w-5xl animate-pulse px-4 py-8 sm:px-6">
      <div className="h-44 rounded-3xl bg-slate-200" />
      <div className="mt-8 space-y-5">
        {[1, 2, 3].map((item) => (
          <div key={item} className="h-28 rounded-2xl bg-slate-100" />
        ))}
      </div>
    </div>
  )
}
