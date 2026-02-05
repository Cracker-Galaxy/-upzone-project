import Link from 'next/link';

export default function Home() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-black text-white p-4 text-center">
      <h1 className="text-5xl font-bold bg-gradient-to-r from-blue-500 to-purple-500 text-transparent bg-clip-text mb-4">
        UPZone
      </h1>
      <p className="text-gray-400 mb-8">The Ultimate Interactive Display Platform</p>
      
      <Link 
        href="/r/space-bar"
        className="px-6 py-3 bg-white text-black rounded-full font-bold hover:bg-gray-200 transition"
      >
        🚀 Try Demo Shop (Space Bar)
      </Link>
    </div>
  );
}