import { feedPlugin } from "@11ty/eleventy-plugin-rss";

const TZ = "Europe/London";

export default function (eleventyConfig) {
  // Static files: archived uploads keep their original WordPress paths so old links still work
  eleventyConfig.addPassthroughCopy("src/wp-content");
  eleventyConfig.addPassthroughCopy("src/css");
  eleventyConfig.addPassthroughCopy({ "src/static": "/" });
  eleventyConfig.addPassthroughCopy({
    "node_modules/@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-{400,700}-{normal,italic}.woff2": "fonts",
  });

  // Posts, oldest first (Eleventy's convention; the blog listing reverses it)
  eleventyConfig.addCollection("posts", (api) =>
    api.getFilteredByGlob("src/posts/**/*.md").sort((a, b) => a.date - b.date)
  );

  // Category and tag listings, built from the front matter of each post
  const termsFrom = (field) => (api) => {
    const map = {};
    for (const post of api.getFilteredByGlob("src/posts/**/*.md")) {
      for (const slug of post.data[field] || []) (map[slug] ||= []).push(post);
    }
    return Object.entries(map)
      .map(([slug, posts]) => ({ slug, posts: posts.sort((a, b) => b.date - a.date) }))
      .sort((a, b) => a.slug.localeCompare(b.slug));
  };
  eleventyConfig.addCollection("categoryList", termsFrom("categories"));
  eleventyConfig.addCollection("tagList", termsFrom("postTags"));

  // GitHub Pages can't do server-side redirects, so old WordPress addresses get
  // small pages that forward visitors (and search engines) to the new location.
  eleventyConfig.addCollection("redirects", (api) => {
    const posts = api.getFilteredByGlob("src/posts/**/*.md");
    const r = [
      { from: "/feed/", to: "/feed.xml", feed: true },
      { from: "/comments/feed/", to: "/feed.xml", feed: true },
      { from: "/curriculum-vitae/", to: "/portfolio/curriculum-vitae/" },
      { from: "/publicit/", to: "/portfolio/publicity/" },
      { from: "/gallery/", to: "/blog/" },
      { from: "/author/dnwood/", to: "/blog/" },
      ...[2, 3, 4, 5].map((n) => ({ from: `/author/dnwood/page/${n}/`, to: `/blog/page/${n}/` })),
      ...[2, 3].map((n) => ({ from: `/category/uncategorized/page/${n}/`, to: "/category/uncategorized/" })),
    ];
    const months = new Set(), years = new Set();
    for (const p of posts) {
      const [, y, m] = p.url.split("/");
      months.add(`/${y}/${m}/`);
      years.add(`/${y}/`);
      r.push({ from: `${p.url}feed/`, to: p.url });  // old per-post comment feeds
    }
    for (const u of [...years, ...months].sort()) r.push({ from: u, to: "/blog/" });
    return r;
  });

  // Filters
  eleventyConfig.addFilter("readableDate", (d) =>
    new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: TZ }).format(new Date(d))
  );
  eleventyConfig.addFilter("readableDateTime", (d) =>
    new Intl.DateTimeFormat("en-GB", {
      day: "numeric", month: "long", year: "numeric", hour: "2-digit", minute: "2-digit", timeZone: TZ,
    }).format(new Date(d))
  );
  eleventyConfig.addFilter("isoDate", (d) => new Date(d).toISOString());
  eleventyConfig.addFilter("termName", (slug, type, terms) => (terms?.[type]?.[slug]) || slug);
  eleventyConfig.addFilter("year", () => new Date().getFullYear());

  eleventyConfig.addPlugin(feedPlugin, {
    type: "rss",
    outputPath: "/feed.xml",
    collection: { name: "posts", limit: 20 },
    metadata: {
      language: "en-GB",
      title: "Denise Marshall",
      subtitle: "(AKA Duck) Senior Technical Author",
      base: "https://www.techaddiction.co.uk/",
      author: { name: "Denise Marshall" },
    },
  });

  return {
    dir: { input: "src", includes: "_includes", data: "_data", output: "public" },
    markdownTemplateEngine: false,
    htmlTemplateEngine: "njk",
  };
}
