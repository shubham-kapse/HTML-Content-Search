"use client";

import { useState, useCallback } from "react";
import toast from "react-hot-toast";
import { processUrl, searchContent, SearchResult } from "@/lib/api";
import UrlForm from "./components/UrlForm";
import SearchForm from "./components/SearchForm";
import ResultsList from "./components/ResultsList";

export default function Home() {
  const [url, setUrl] = useState("");
  const [searchQuery, setSearchQuery] = useState("");
  const [processing, setProcessing] = useState(false);
  const [searching, setSearching] = useState(false);
  const [results, setResults] = useState<SearchResult[]>([]);
  const [processedUrl, setProcessedUrl] = useState<string | null>(null);

  const handleProcessUrl = useCallback(async (e: React.FormEvent) => {
    e.preventDefault();
    if (!url.trim()) {
      toast.error("Please enter a URL");
      return;
    }

    setProcessing(true);
    setResults([]);
    setProcessedUrl(null);
    
    const loadingToast = toast.loading("Processing URL...");

    try {
      const data = await processUrl(url);
      toast.success(
        `Successfully processed ${data.chunks_created} chunks from ${data.url}`,
        { id: loadingToast }
      );
      setProcessedUrl(data.url);
      setSearchQuery(""); // Clear search query for new search
    } catch (err) {
      let errorMessage = "Failed to process URL";
      
      if (err instanceof TypeError && err.message.includes("fetch")) {
        errorMessage = "Cannot connect to server. Please make sure the backend is running.";
      } else if (err instanceof Error) {
        errorMessage = err.message;
      }
      
      toast.error(errorMessage, { id: loadingToast });
    } finally {
      setProcessing(false);
    }
  }, [url]);

  const handleSearch = useCallback(async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) {
      toast.error("Please enter a search query");
      return;
    }

    if (!processedUrl) {
      toast.error("Please process a URL first before searching");
      return;
    }

    setSearching(true);
    const loadingToast = toast.loading("Searching...");

    try {
      const data = await searchContent(searchQuery);
      setResults(data.results);
      
      if (data.results.length === 0) {
        toast.error(
          "No results found above relevance threshold. Try a different query or check if the URL was processed correctly.",
          { id: loadingToast, duration: 6000 }
        );
      } else {
        toast.success(
          `Found ${data.results.length} relevant result${data.results.length > 1 ? 's' : ''}`,
          { id: loadingToast }
        );
      }
    } catch (err) {
      let errorMessage = "Search failed";
      
      if (err instanceof TypeError && err.message.includes("fetch")) {
        errorMessage = "Cannot connect to server. Please make sure the backend is running.";
      } else if (err instanceof Error) {
        errorMessage = err.message;
      }
      
      toast.error(errorMessage, { id: loadingToast });
      setResults([]);
    } finally {
      setSearching(false);
    }
  }, [searchQuery, processedUrl]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900">
      {/* Animated background elements */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-40 -right-40 w-80 h-80 bg-purple-300 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-blob"></div>
        <div className="absolute -bottom-40 -left-40 w-80 h-80 bg-indigo-300 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-blob animation-delay-2000"></div>
        <div className="absolute top-1/2 left-1/2 w-80 h-80 bg-blue-300 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-blob animation-delay-4000"></div>
      </div>

      <div className="container mx-auto px-4 py-8 max-w-6xl relative z-10">
        {/* Header */}
        <div className="text-center mb-12 animate-fade-in">
          <div className="inline-block mb-4">
            <div className="flex items-center justify-center w-16 h-16 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-2xl shadow-lg transform rotate-3 hover:rotate-6 transition-transform duration-300">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </div>
          </div>
          <h1 className="text-5xl md:text-6xl font-extrabold bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 bg-clip-text text-transparent mb-4">
            HTML Content Search
          </h1>
          <p className="text-lg md:text-xl text-gray-600 dark:text-gray-400 max-w-2xl mx-auto">
            Process any website and search through its content using <span className="font-semibold text-purple-600 dark:text-purple-400">semantic AI search</span>
          </p>
        </div>

        <UrlForm
          url={url}
          onUrlChange={setUrl}
          onProcess={handleProcessUrl}
          processing={processing}
        />

        <SearchForm
          searchQuery={searchQuery}
          onSearchChange={setSearchQuery}
          onSearch={handleSearch}
          searching={searching}
          disabled={!processedUrl}
        />

        <ResultsList results={results} />

        {/* Empty State */}
        {!results.length && !searching && processedUrl && (
          <div className="text-center py-16 animate-fade-in">
            <div className="inline-flex items-center justify-center w-24 h-24 bg-gradient-to-br from-indigo-100 to-purple-100 dark:from-indigo-900/30 dark:to-purple-900/30 rounded-3xl mb-6">
              <svg className="w-12 h-12 text-indigo-600 dark:text-indigo-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </div>
            <p className="text-xl font-semibold text-gray-700 dark:text-gray-300 mb-2">
              Ready to search!
            </p>
            <p className="text-gray-500 dark:text-gray-400">
              Enter a search query above to find relevant content chunks
            </p>
          </div>
        )}
        </div>
    </div>
  );
}
