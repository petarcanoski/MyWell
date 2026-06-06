"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@/contexts/auth-context";
import { Card, CardContent } from "@/components/ui/card";
import { motion, AnimatePresence } from "framer-motion";

interface PositivityPost {
  id: string;
  message: string;
  emoji: string | null;
  upvotes: number;
  downvotes: number;
  created_at: string;
  is_safe: boolean;
}

interface WallResponse {
  total_posts: number;
  posts: PositivityPost[];
}

export default function SocialPage() {
  const { token } = useAuth();
  const [posts, setPosts] = useState<PositivityPost[]>([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState("");
  const [emoji, setEmoji] = useState<string>("");
  const [submitted, setSubmitted] = useState(false);
  const [votedPosts, setVotedPosts] = useState<Set<string>>(new Set());

  const emojis = ["❤️", "🙏", "✨", "🌟", "💪", "😊", "🎉", "💜"];

  // Fetch wall feed
  useEffect(() => {
    const fetchWall = async () => {
      try {
        setLoading(true);
        const response = await fetch(
          `${process.env.NEXT_PUBLIC_API_BASE_URL}/api/v1/social/wall/feed?limit=50`,
          { headers: token ? { Authorization: `Bearer ${token}` } : {} }
        );

        if (response.ok) {
          const data: WallResponse = await response.json();
          setPosts(data.posts);
        }
      } catch (error) {
        console.error("Failed to fetch posts:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchWall();
  }, [token, submitted]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim() || !token) return;

    try {
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_BASE_URL}/api/v1/social/wall/post`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            message: message.trim(),
            emoji: emoji || null,
          }),
        }
      );

      if (response.ok) {
        setMessage("");
        setEmoji("");
        setSubmitted(!submitted);
      }
    } catch (error) {
      console.error("Failed to post:", error);
    }
  };

  const handleVote = async (postId: string, voteType: "upvote" | "downvote") => {
    if (!token || votedPosts.has(postId)) return;

    try {
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_BASE_URL}/api/v1/social/wall/vote/${postId}`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({ vote_type: voteType }),
        }
      );

      if (response.ok) {
        const updated: PositivityPost = await response.json();
        setPosts(posts.map((p) => (p.id === postId ? updated : p)));
        setVotedPosts(new Set([...votedPosts, postId]));
      }
    } catch (error) {
      console.error("Vote failed:", error);
    }
  };

  return (
    <div className="space-y-8">
      <section>
        <h1 className="text-3xl font-bold mb-2">💬 Positivity Wall</h1>
        <p className="text-muted-foreground">
          Share anonymous messages of encouragement and support
        </p>
      </section>

      {/* Submission form */}
      {token && (
        <Card className="bg-gradient-to-r from-pink-50 to-purple-50 border-pink-200">
          <CardContent className="pt-6">
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="text-sm font-semibold mb-2 block">
                  What is your message of encouragement?
                </label>
                <textarea
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  placeholder="Share a kind word, motivation, or support... (max 300 chars)"
                  maxLength={300}
                  className="w-full p-3 rounded-lg border border-pink-200 bg-white focus:outline-none focus:ring-2 focus:ring-pink-400 resize-none"
                  rows={4}
                />
                <div className="text-xs text-muted-foreground mt-1">
                  {message.length}/300 characters
                </div>
              </div>

              <div>
                <label className="text-sm font-semibold mb-2 block">
                  Add an emoji (optional)
                </label>
                <div className="flex flex-wrap gap-2">
                  {emojis.map((em) => (
                    <button
                      key={em}
                      type="button"
                      onClick={() => setEmoji(emoji === em ? "" : em)}
                      className={`text-2xl p-2 rounded-lg transition-all ${
                        emoji === em
                          ? "bg-pink-300 scale-125"
                          : "bg-white border border-pink-200 hover:bg-pink-50"
                      }`}
                    >
                      {em}
                    </button>
                  ))}
                </div>
              </div>

              <button
                type="submit"
                disabled={!message.trim()}
                className="w-full bg-gradient-to-r from-pink-500 to-purple-500 text-white font-semibold py-3 rounded-lg hover:shadow-lg disabled:opacity-50"
              >
                ✨ Post to Wall
              </button>
            </form>
          </CardContent>
        </Card>
      )}

      {/* Posts feed */}
      {loading ? (
        <div className="flex justify-center py-12">
          <div className="text-center">
            <div className="text-2xl mb-2">💬 Loading wall...</div>
            <p className="text-muted-foreground">Gathering messages of hope</p>
          </div>
        </div>
      ) : posts.length === 0 ? (
        <div className="text-center py-12">
          <div className="text-2xl mb-2">💫 Be the first to share!</div>
          <p className="text-muted-foreground">Your message of encouragement can brighten someone's day</p>
        </div>
      ) : (
        <section className="space-y-4">
          <h2 className="text-xl font-semibold">Recent messages ({posts.length})</h2>
          <AnimatePresence>
            <div className="grid gap-4 lg:grid-cols-2">
              {posts.map((post, idx) => (
                <motion.div
                  key={post.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  transition={{ delay: idx * 0.05 }}
                >
                  <Card className="bg-gradient-to-br from-blue-50 to-indigo-50 border-blue-200 hover:shadow-lg transition-all">
                    <CardContent className="pt-6">
                      <div className="flex items-start justify-between mb-3">
                        <div className="text-4xl">{post.emoji || "💭"}</div>
                        {!post.is_safe && (
                          <span className="text-xs bg-yellow-100 text-yellow-800 px-2 py-1 rounded-full">
                            Flagged
                          </span>
                        )}
                      </div>

                      <p className="text-base leading-relaxed mb-4 text-gray-700">
                        "{post.message}"
                      </p>

                      <div className="flex items-center justify-between text-sm text-muted-foreground">
                        <div className="text-xs">
                          {new Date(post.created_at).toLocaleDateString()}
                        </div>
                        <div className="flex gap-3">
                          <button
                            onClick={() => handleVote(post.id, "upvote")}
                            disabled={!token || votedPosts.has(post.id)}
                            className="flex items-center gap-1 hover:text-green-600 disabled:opacity-50"
                          >
                            👍 {post.upvotes}
                          </button>
                          <button
                            onClick={() => handleVote(post.id, "downvote")}
                            disabled={!token || votedPosts.has(post.id)}
                            className="flex items-center gap-1 hover:text-red-600 disabled:opacity-50"
                          >
                            👎 {post.downvotes}
                          </button>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </motion.div>
              ))}
            </div>
          </AnimatePresence>
        </section>
      )}

      {/* Footer info */}
      <Card className="bg-gradient-to-r from-green-50 to-emerald-50 border-green-200">
        <CardContent className="pt-6">
          <h3 className="font-semibold mb-2">🛡️ Safe Community</h3>
          <p className="text-sm text-muted-foreground">
            All messages are posted anonymously. Our smart moderation system helps keep this a safe,
            supportive space for everyone. Posts that are inappropriate are automatically flagged for review.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}

