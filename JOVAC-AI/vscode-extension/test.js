const assert=require('assert');const {build,parse}=require('./core');
assert.equal(build('a = 1\nprint(a)\n',[{line:2,comment:'Show the result'}],'python',1,3),'a = 1\n# Show the result\nprint(a)\n');
assert.equal(build('int a = 1;\r\nreturn a;',[{line:2,comment:'Return result'}],'cpp',1,2),'int a = 1;\r\n// Return result\r\nreturn a;');
assert.throws(()=>build('/* comment */\nint a;',[{line:2,comment:'x'}],'cpp',1,2));
assert.throws(()=>build('a=1',[{line:1,comment:'x\ny'}],'python',1,1));
assert.equal(parse('{"comments":[{"line":1,"comment":"x"}]}')[0].line,1);
console.log('5 core assertions passed');
