import React from 'react';
import { Outlet } from 'react-router-dom';
import Navbar from '../components/Navbar';
import Footer from '../components/Footer';
import ChatbotWidget from '../components/ai/ChatbotWidget';
import ChatbotLauncher from '../components/ai/ChatbotLauncher';

export default function MainLayout({ isChatOpen, setIsChatOpen, chatQuery, onOpenChatbot }) {
  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-800">
      <Navbar onOpenChatbot={() => onOpenChatbot()} />
      <main className="flex-1">
        <Outlet context={{ openChatbot: onOpenChatbot }} />
      </main>
      <Footer />

      {/* Floating AI Assistant Launcher & Widget */}
      <ChatbotLauncher isOpen={isChatOpen} onClick={() => onOpenChatbot()} />
      <ChatbotWidget
        isOpen={isChatOpen}
        onClose={() => setIsChatOpen(false)}
        initialQuery={chatQuery}
      />
    </div>
  );
}
