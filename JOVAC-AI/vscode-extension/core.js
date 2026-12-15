const supported = ['python','java','c','cpp','javascript','typescript'];
function build(source, items, language, first, last) {
 if (!Array.isArray(items)) throw Error('Model did not return a comment list.');
 const lines=source.split(/\r?\n/), eol=source.includes('\r\n')?'\r\n':'\n';
 const insert=new Map();
 // Restrict automatic insertion for non-Python to ordinary source without ambiguous lexical constructs.
 if(language!=='python' && (/\\\r?\n|\?\?\/|\b__LINE__\b|^\s*#\s*line\b|\/\*|R"|"""|`|\\u[0-9a-f]{4}/im.test(source))) throw Error('This file contains constructs requiring a full language parser. Automatic insertion is disabled.');
 for(const item of items.slice(0,40)) {
  if(!item || !Number.isInteger(item.line) || item.line<first || item.line>last || item.line>lines.length) continue;
  const line=lines[item.line-1];
  if(!line.trim() || /^\s*(#|\/\/|\/\*|\*)/.test(line)) continue;
  if(language==='python' && item.line<=2 && /^\s*#.*coding[:=]/m.test(lines.slice(0,2).join('\n'))) continue;
  if(typeof item.comment!=='string') continue;
  const comment=item.comment.trim();
  if(!comment || comment.length>240 || /[\r\n\\\u0000-\u001f\u007f-\u009f\u2028\u2029]|\?\?\/|coding\s*[:=]|type\s*:|noqa|noinspection|sourceMappingURL/i.test(comment)) continue;
  insert.set(item.line, (line.match(/^\s*/)||[''])[0]+(language==='python'?'# ':'// ')+comment);
 }
 if(!insert.size) throw Error('No usable comments were generated. Try again with a smaller selection.');
 return lines.flatMap((line,i)=>insert.has(i+1)?[insert.get(i+1),line]:[line]).join(eol);
}
function parse(text){const cleaned=text.trim().replace(/^```(?:json)?\s*/i,'').replace(/\s*```$/,''); const data=JSON.parse(cleaned);return Array.isArray(data)?data:data.comments;}
module.exports={build,parse,supported};
