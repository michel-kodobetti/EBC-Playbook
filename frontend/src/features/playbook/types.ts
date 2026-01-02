export type PlayCategory = "defense" | "offense" | "inbound";

export type Play = {
  _id: string;
  category: PlayCategory;
  name: string;
  title: string;
  objective: string;
  key_rules: string[];
  roles: string[];
  keywords: string[];
  source?: {
    pdf?: { name: string };
    videoUrl?: string;
    videoStartSec?: number;
  };
};
