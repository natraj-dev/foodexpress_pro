import ChatPanel from "../../components/ChatPanel";

export default function SupportChat() {
  return (
    <div className="max-w-2xl mx-auto px-4 md:px-6 py-8">
      <h1 className="font-display text-2xl text-ink mb-1">Support</h1>
      <p className="text-sm text-slate-muted mb-6">Chat with our AI assistant about orders, refunds, or deliveries -- 24/7.</p>
      <ChatPanel threadType="CUSTOMER_SUPPORT" placeholder="Ask about an order, refund, or delivery..." emptyText="Ask me anything about your orders." />
    </div>
  );
}
