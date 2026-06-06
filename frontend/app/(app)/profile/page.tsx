"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@/contexts/auth-context";

export default function ProfilePage() {
  const { token } = useAuth();
  const [loading, setLoading] = useState(true);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [age, setAge] = useState<number | null>(null);
  const [gender, setGender] = useState<string | null>(null);
  const [message, setMessage] = useState("");

  useEffect(() => {
    const fetchProfile = async () => {
      if (!token) return;
      setLoading(true);
      try {
        const res = await fetch(`${process.env.NEXT_PUBLIC_API_BASE_URL}/api/v1/auth/me`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        if (res.ok) {
          const data = await res.json();
          setName(data.name || "");
          setEmail(data.email || "");
          setAge(data.age ?? null);
          setGender(data.gender ?? null);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchProfile();
  }, [token]);

  const handleSave = async () => {
    if (!token) return;
    try {
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_BASE_URL}/api/v1/auth/me`, {
        method: "PUT",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify({ name, age, gender }),
      });
      if (res.ok) {
        setMessage("Profile updated successfully 🎉");
      } else {
        setMessage("Failed to update profile");
      }
    } catch (err) {
      console.error(err);
      setMessage("Failed to update profile");
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">🧑‍💼 Profile</h1>
      {loading ? (
        <div>Loading...</div>
      ) : (
        <div className="grid gap-4 max-w-xl">
          <div>
            <label className="text-sm font-semibold">Name</label>
            <input value={name} onChange={(e) => setName(e.target.value)} className="w-full p-2 text-black rounded-md border" />
          </div>
          <div>
            <label className="text-sm font-semibold">Email</label>
            <input value={email} disabled className="w-full p-2 text-black rounded-md border bg-gray-50" />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-sm font-semibold ">Age</label>
              <input type="number" value={age ?? ""} onChange={(e) => setAge(e.target.value ? parseInt(e.target.value) : null)} className="w-full p-2 rounded-md border text-black" />
            </div>
            <div>
              <label className="text-sm font-semibold">Gender</label>
              <select value={gender ?? ""} onChange={(e) => setGender(e.target.value || null)} className=" text-black w-full p-2 rounded-md border">
                <option value="">Prefer not to say</option>
                <option value="male">Male</option>
                <option value="female">Female</option>
                <option value="other">Other</option>
                <option value="prefer_not_to_say">Prefer not to say</option>
              </select>
            </div>
          </div>

          <div className="flex gap-3">
            <button onClick={handleSave} className="px-6 py-2 rounded-lg bg-gradient-to-r from-purple-500 to-pink-500 text-white pulse-soft">
              Save
            </button>
            <div className="text-sm text-muted-foreground flex items-center">{message}</div>
          </div>
        </div>
      )}
    </div>
  );
}

