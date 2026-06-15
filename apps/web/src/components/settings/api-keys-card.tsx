"use client";

import { useEffect, useState } from "react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000";

export function ApiKeysCard() {
  const [saving, setSaving] = useState(false);
  const [localStorageMode, setLocalStorageMode] = useState(true);
  const [hfToken, setHfToken] = useState("");
  const [b2KeyId, setB2KeyId] = useState("");
  const [b2Key, setB2Key] = useState("");
  const [b2Bucket, setB2Bucket] = useState("");
  const [b2Region, setB2Region] = useState("");
  const [statusText, setStatusText] = useState<string>("");

  useEffect(() => {
    fetch(`${API_BASE}/config/credentials`)
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => {
        if (!data) return;
        setLocalStorageMode(Boolean(data.local_storage));
        if (data.b2_bucket_name) setB2Bucket(data.b2_bucket_name);
        if (data.b2_region) setB2Region(data.b2_region);
        const parts = [
          data.local_storage ? "Local Disk Storage" : "Backblaze B2",
          data.hf_token_configured ? "HF Token configured" : "HF Token not set",
        ];
        setStatusText(parts.join(" · "));
      })
      .catch(() => {});
  }, []);

  const handleSave = async () => {
    setSaving(true);
    try {
      const res = await fetch(`${API_BASE}/config/credentials`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          hf_token: hfToken,
          local_storage: localStorageMode,
          b2_application_key_id: b2KeyId,
          b2_application_key: b2Key,
          b2_bucket_name: b2Bucket,
          b2_region: b2Region,
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      setHfToken("");
      setB2Key("");
      setStatusText(
        `${data.local_storage ? "Local Disk Storage" : "Backblaze B2"} · ${
          data.hf_token_configured ? "HF Token configured" : "HF Token not set"
        }`,
      );
      toast.success("API & storage credentials saved to .env");
    } catch (err) {
      toast.error("Failed to save credentials", {
        description: err instanceof Error ? err.message : "Backend unreachable",
      });
    } finally {
      setSaving(false);
    }
  };

  return (
    <Card>
      <CardHeader className="border-b border-border py-4 px-5 flex flex-row items-center justify-between">
        <CardTitle className="card-title">API &amp; Storage Credentials</CardTitle>
        {statusText && (
          <span className="text-xs text-muted-foreground">{statusText}</span>
        )}
      </CardHeader>
      <CardContent className="p-5 space-y-4">
        <div className="space-y-1.5">
          <Label htmlFor="hf-token">HuggingFace Token (HF_TOKEN)</Label>
          <Input
            id="hf-token"
            type="password"
            placeholder="hf_... (optional, only needed for gated models)"
            value={hfToken}
            onChange={(e) => setHfToken(e.target.value)}
          />
        </div>

        <div className="flex items-center justify-between rounded-lg border border-border p-3">
          <div>
            <Label htmlFor="local-storage-switch">Use Local Disk Storage</Label>
            <p className="text-xs text-muted-foreground mt-0.5">
              Store PDFs and page images locally without Backblaze B2 credentials.
            </p>
          </div>
          <Switch
            id="local-storage-switch"
            checked={localStorageMode}
            onCheckedChange={setLocalStorageMode}
          />
        </div>

        {!localStorageMode && (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
            <div className="space-y-1.5">
              <Label htmlFor="b2-key-id">B2 Application Key ID</Label>
              <Input
                id="b2-key-id"
                type="password"
                placeholder="Key ID"
                value={b2KeyId}
                onChange={(e) => setB2KeyId(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="b2-key">B2 Application Key</Label>
              <Input
                id="b2-key"
                type="password"
                placeholder="Application Key"
                value={b2Key}
                onChange={(e) => setB2Key(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="b2-bucket">B2 Bucket Name</Label>
              <Input
                id="b2-bucket"
                placeholder="my-colpali-corpus"
                value={b2Bucket}
                onChange={(e) => setB2Bucket(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="b2-region">B2 Region</Label>
              <Input
                id="b2-region"
                placeholder="us-west-004"
                value={b2Region}
                onChange={(e) => setB2Region(e.target.value)}
              />
            </div>
          </div>
        )}

        <div className="flex justify-end">
          <Button type="button" onClick={handleSave} disabled={saving}>
            {saving ? "Saving..." : "Save API Credentials"}
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
