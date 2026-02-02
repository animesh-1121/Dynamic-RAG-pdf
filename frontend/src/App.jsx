import { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import { Send, Upload, CheckCircle, AlertCircle, FileText, Loader2, ShieldCheck, ChevronDown, ChevronUp, Cpu } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'

function App() {
  const [query, setQuery] = useState('')
  const [messages, setMessages] = useState([]) // { role: 'user' | 'assistant', content: string, verification?: object, sources?: array }
  const [loading, setLoading] = useState(false)
  const [systemStatus, setSystemStatus] = useState({ status: 'Connecting...', documents_indexed: 0 })
  const [uploading, setUploading] = useState(false)

  const messagesEndRef = useRef(null)
  const fileInputRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  useEffect(() => {
    checkStatus()
    const interval = setInterval(checkStatus, 5000)
    return () => clearInterval(interval)
  }, [])

  const checkStatus = async () => {
    try {
      const res = await axios.get('/status')
      setSystemStatus(res.data)
    } catch (e) {
      setSystemStatus({ status: 'Offline', documents_indexed: 0 })
    }
  }

  const handleUpload = async (e) => {
    const files = e.target.files
    if (!files.length) return

    setUploading(true)
    const formData = new FormData()
    for (let i = 0; i < files.length; i++) {
      formData.append('files', files[i])
    }

    try {
      await axios.post('/upload', formData)
      // Refresh status to see new doc count
      checkStatus()
      addMessage('system', `Successfully uploaded ${files.length} documents.`)
    } catch (error) {
      addMessage('system', `Upload failed: ${error.message}`)
    } finally {
      setUploading(false)
      if (fileInputRef.current) fileInputRef.current.value = ''
    }
  }

  const addMessage = (role, content, verification = null, sources = []) => {
    setMessages(prev => [...prev, { role, content, verification, sources }])
  }

  const handleSend = async () => {
    if (!query.trim() || loading) return

    const currentQuery = query
    setQuery('')
    addMessage('user', currentQuery)
    setLoading(true)

    try {
      const res = await axios.post('/query', { query: currentQuery })
      const { answer, verification, sources } = res.data
      addMessage('assistant', answer, verification, sources)
    } catch (error) {
      addMessage('assistant', `Error: ${error.message || 'Failed to get response'}`)
    } finally {
      setLoading(false)
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="flex h-screen w-full text-slate-200 font-sans overflow-hidden">
      {/* Sidebar */}
      <div className="w-80 glass-panel flex flex-col p-6 space-y-8 flex-shrink-0 z-10 transition-all duration-300">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-blue-600 rounded-lg shadow-lg shadow-blue-500/20">
            <ShieldCheck className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="font-bold text-xl tracking-wide text-white">VeriRAG</h1>
            <p className="text-xs text-slate-400">Self-Verifying System</p>
          </div>
        </div>

        {/* Status Card */}
        <div className="glass rounded-xl p-4 space-y-3">
          <div className="flex items-center justify-between text-sm">
            <span className="text-slate-400">System Status</span>
            <span className={`px-2 py-0.5 rounded-full text-xs font-medium flex items-center gap-1 ${systemStatus.status === 'Ready' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' :
              systemStatus.status === 'Offline' ? 'bg-red-500/10 text-red-400 border border-red-500/20' :
                'bg-amber-500/10 text-amber-400 border border-amber-500/20'
              }`}>
              {systemStatus.status === 'Ready' && <div className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />}
              {systemStatus.status}
            </span>
          </div>
          <div className="flex items-center justify-between text-sm">
            <span className="text-slate-400">Docs Indexed</span>
            <span className="font-mono text-white">{systemStatus.documents_indexed}</span>
          </div>
          {systemStatus.status === 'Initializing' && (
            <div className="text-xs text-amber-300 animate-pulse mt-2">
              Loading Local LLM (GPT4All)...
            </div>
          )}
        </div>

        {/* Actions */}
        <div className="flex-1">
          <input
            type="file"
            multiple
            ref={fileInputRef}
            className="hidden"
            onChange={handleUpload}
            accept=".pdf,.txt,.md"
          />
          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading || systemStatus.status !== 'Ready'}
            className="w-full py-3 px-4 rounded-xl flex items-center justify-center space-x-2 
                           bg-slate-700/50 hover:bg-slate-700/80 border border-slate-600/50 transition-all
                           disabled:opacity-50 disabled:cursor-not-allowed group"
          >
            {uploading ? (
              <Loader2 className="w-5 h-5 animate-spin text-blue-400" />
            ) : (
              <Upload className="w-5 h-5 text-blue-400 group-hover:scale-110 transition-transform" />
            )}
            <span>Upload Documents</span>
          </button>
          <p className="text-xs text-center text-slate-500 mt-2">Supports PDF, TXT, MD</p>
        </div>

        {/* Footer */}
        <div className="mt-auto pt-6 border-t border-slate-700/30 text-xs text-slate-500 text-center">
          <p>Running Locally</p>
          <p className="font-mono mt-1 opacity-50">GPT4All + Sentence-Transformers</p>
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col relative z-0">

        {/* Header/Top Bar */}
        <div className="glass p-4 absolute top-0 w-full z-10 flex justify-between items-center px-8 border-b-0 border-white/5">
          <div className="flex items-center space-x-2 text-sm text-slate-400">
            <Cpu className="w-4 h-4" />
            <span>Model: Meta-Llama-3-8B-Instruct</span>
          </div>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-8 pt-20 space-y-6 scroll-smooth">
          {messages.length === 0 && (
            <div className="h-full flex flex-col items-center justify-center text-slate-500/50 space-y-4">
              <ShieldCheck className="w-16 h-16 opacity-20" />
              <p className="text-lg font-medium">Ready to verify.</p>
            </div>
          )}

          {messages.map((msg, idx) => (
            <MessageItem key={idx} msg={msg} />
          ))}

          {loading && (
            <div className="flex items-start space-x-4 animate-fade-in max-w-3xl">
              <div className="w-8 h-8 rounded-full bg-blue-600/20 flex items-center justify-center border border-blue-500/30 flex-shrink-0">
                <Loader2 className="w-4 h-4 text-blue-400 animate-spin" />
              </div>
              <div className="glass rounded-2xl rounded-tl-sm px-6 py-4">
                <div className="flex space-x-1.5">
                  <div className="w-2 h-2 rounded-full bg-blue-400 animate-bounce" style={{ animationDelay: '0ms' }} />
                  <div className="w-2 h-2 rounded-full bg-blue-400 animate-bounce" style={{ animationDelay: '150ms' }} />
                  <div className="w-2 h-2 rounded-full bg-blue-400 animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="p-6 pb-8 bg-gradient-to-t from-[#0f172a] via-[#0f172a] to-transparent">
          <div className="max-w-4xl mx-auto relative group">
            <textarea
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={handleKeyPress}
              placeholder="Ask a question about your documents..."
              className="w-full glass bg-slate-800/50 text-white placeholder-slate-400 rounded-2xl pl-6 pr-16 py-4 
                               resize-none shadow-xl shadow-black/20 focus:ring-2 focus:ring-blue-500/50 
                               border border-slate-700/50 transition-all outline-none"
              rows={1}
              style={{ minHeight: '60px' }}
            />
            <button
              onClick={handleSend}
              disabled={!query.trim() || loading}
              className="absolute right-3 top-3 p-2.5 bg-blue-600 hover:bg-blue-500 text-white rounded-xl 
                               shadow-lg hover:shadow-blue-500/25 transition-all disabled:opacity-0 disabled:scale-90"
            >
              <Send className="w-5 h-5" />
            </button>
          </div>
          <p className="text-center text-xs text-slate-600 mt-3">
            AI can make mistakes. Please verify important information.
          </p>
        </div>
      </div>
    </div>
  )
}

function MessageItem({ msg }) {
  const isUser = msg.role === 'user'
  const [expanded, setExpanded] = useState(false)
  const isSystem = msg.role === 'system'

  if (isSystem) {
    return (
      <div className="flex justify-center my-4 animate-fade-in">
        <span className="text-xs bg-slate-800/50 text-slate-400 px-3 py-1 rounded-full border border-slate-700">
          {msg.content}
        </span>
      </div>
    )
  }

  return (
    <div className={`flex items-start space-x-4 animate-fade-in ${isUser ? 'flex-row-reverse space-x-reverse' : ''} max-w-4xl mx-auto`}>
      <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 border 
                ${isUser ? 'bg-slate-700 border-slate-600' : 'bg-blue-600/20 border-blue-500/30'}`}>
        {isUser ? (
          <span className="text-xs font-bold text-white">You</span>
        ) : (
          <Cpu className="w-4 h-4 text-blue-400" />
        )}
      </div>

      <div className={`flex flex-col space-y-2 max-w-[85%] ${isUser ? 'items-end' : 'items-start'}`}>
        <div className={`px-6 py-4 rounded-2xl shadow-sm leading-relaxed whitespace-pre-wrap ${isUser ? 'bg-slate-700 text-white rounded-tr-sm' : 'glass text-slate-100 rounded-tl-sm'
          }`}>
          {msg.content}
        </div>

        {/* Verification & Sources (Only for Assistant) */}
        {!isUser && msg.verification && (
          <div className="w-full mt-2">
            <button
              onClick={() => setExpanded(!expanded)}
              className={`flex items-center space-x-2 text-xs font-medium px-3 py-1.5 rounded-lg border transition-colors ${msg.verification.status.includes('Unsupported') ? 'bg-red-500/10 text-red-400 border-red-500/20' :
                msg.verification.status.includes('Partially') ? 'bg-amber-500/10 text-amber-400 border-amber-500/20' :
                  'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
                }`}
            >
              {msg.verification.status.includes('Unsupported') ? <AlertCircle className="w-3.5 h-3.5" /> :
                msg.verification.status.includes('Partially') ? <AlertCircle className="w-3.5 h-3.5" /> :
                  <CheckCircle className="w-3.5 h-3.5" />}
              <span>Verification: {msg.verification.status}</span>
              {expanded ? <ChevronUp className="w-3 h-3 ml-1" /> : <ChevronDown className="w-3 h-3 ml-1" />}
            </button>

            <AnimatePresence>
              {expanded && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: 'auto' }}
                  exit={{ opacity: 0, height: 0 }}
                  className="overflow-hidden"
                >
                  <div className="mt-2 p-4 rounded-xl bg-black/20 border border-white/5 space-y-3 text-sm">
                    <div>
                      <span className="text-slate-500 text-xs uppercase tracking-wider font-bold">Resoning</span>
                      <p className="text-slate-300 mt-1">{msg.verification.reasoning || "No reasoning provided."}</p>
                    </div>
                    {msg.verification.notes && (
                      <div>
                        <span className="text-slate-500 text-xs uppercase tracking-wider font-bold">Evidence</span>
                        <p className="text-slate-300 mt-1">{msg.verification.notes}</p>
                      </div>
                    )}
                    {msg.sources && msg.sources.length > 0 && (
                      <div>
                        <span className="text-slate-500 text-xs uppercase tracking-wider font-bold block mb-3">Source Context</span>
                        <div className="grid grid-cols-1 gap-3">
                          {msg.sources.map((src, i) => (
                            <div key={i} className="bg-slate-900/40 rounded-lg border border-slate-700/50 p-3 hover:border-blue-500/20 transition-all hover:bg-slate-900/60 group">
                              <div className="flex items-center space-x-2 mb-2 pb-2 border-b border-slate-800/50">
                                <div className="p-1.5 bg-blue-500/10 rounded flex-shrink-0 group-hover:bg-blue-500/20 transition-colors">
                                  <FileText className="w-3.5 h-3.5 text-blue-400" />
                                </div>
                                <span className="text-[11px] text-blue-300 font-medium truncate flex-1" title={src.source}>
                                  {src.source.split('\\').pop().split('/').pop()}
                                </span>
                                <span className="text-[9px] uppercase tracking-wider text-slate-500 font-mono">
                                  ID: {src.id}
                                </span>
                              </div>
                              <div className="text-[11px] text-slate-300/80 leading-relaxed font-serif pl-1 border-l-2 border-slate-700/50 group-hover:border-blue-500/30 transition-colors">
                                "{src.text || "Snippet not available"}"
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        )}
      </div>
    </div>
  )
}

export default App
