import {getLlama,LlamaChatSession} from "node-llama-cpp"
import {createInterface} from "node:readline"
const llama=await getLlama({gpu:false,build:"never"})
const model=await llama.loadModel({modelPath:"models/chat.gguf"})
const context=await model.createContext({contextSize:4096,threads:4})
const grammar=await llama.createGrammar({grammar:'root ::= [0-5]'})
const sequence=context.getSequence()
console.log("READY")
for await(const line of createInterface({input:process.stdin})){
 const {system,question}=JSON.parse(line)
 await sequence.clearHistory()
 const session=new LlamaChatSession({contextSequence:sequence,systemPrompt:system})
 const answer=await session.prompt(question,{grammar,temperature:0,maxTokens:8})
 console.log("RESULT "+JSON.stringify(answer))
 session.dispose({disposeSequence:false})
}
