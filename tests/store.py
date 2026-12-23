"""Run from repository root with Playwright. No orders or production writes."""
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import os,threading
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:%s/'%server.server_port
gif='data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw=='
shop=dict(id='test',name='Тест',category='Еда',phone='89990000000',owner_id='owner',x=2100,y=2800)
item=dict(id='one',business_id='test',name='Хлеб',category='Еда',unit='шт.',available=True,article=1234,price=45,photo=gif,detail_text='Описание',gallery=[gif.replace('AAAAAP','AAAA/P')])
def route(r):
 if r.request.url.startswith((url,'blob:','data:')):return r.continue_()
 u=urlparse(r.request.url)
 if not (u.hostname or '').endswith('supabase.co'):return r.abort()
 headers={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'GET,POST,PATCH'}
 if r.request.method=='OPTIONS':return r.fulfill(status=204,headers=headers)
 if u.path.endswith('/token'):return r.fulfill(status=503,json={},headers=headers)
 result={'businesses':[shop],'products':[item],'profiles':[dict(role='admin')],'user':dict(id='admin')}.get(u.path.split('/')[-1],[])
 r.fulfill(json=result,headers=headers)
with sync_playwright() as pw:
 wk=os.getenv('WEBKIT_BIN')
 b=pw.webkit.launch(executable_path=wk) if wk else pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page(viewport=dict(width=390,height=844),has_touch=True,is_mobile=True)
 errors=[]
 p.on('pageerror',lambda e:(print(e),errors.append(str(e))))
 p.route('**/*',route)
 p.goto(url+'?shop=test')
 p.wait_for_function("selected==='test'&&data.products.length===1",timeout=12000)
 assert p.evaluate("productMatches(data.products[0],'хлеб 1234')")
 p.evaluate("openProduct('one')")
 p.wait_for_function("document.querySelector('#product-photo-main')?.naturalWidth===1")
 assert p.evaluate("""async()=>{
  productPhotoMove(1);
  const img=$('product-photo-main'),file=new File([await (await fetch(window.__productDialogPhotos[0])).blob()],'a.gif',{type:'image/gif'});
  return productPhotoIndex===1&&getComputedStyle(img).objectFit==='contain'&&await getPhoto(file)===window.__productDialogPhotos[0]
 }""")
 assert p.evaluate("""()=>{closeDialog();addCart('one');window.open=u=>window.target=u;sendCart('test');return target.startsWith('https://wa.me/79990000000?')&&decodeURIComponent(target).includes('Хлеб')}""")
 print('Link, search, GIF, gallery, cart and WhatsApp URL OK')
 p.goto(url+'admin.html')
 p.wait_for_function('online&&!refreshing')
 assert p.evaluate("!isAdmin()&&!canEdit(data.businesses[0])")
 p.evaluate("session={access_token:'local'};refresh()")
 assert p.evaluate("isAdmin()")
 p.evaluate("editProduct('test','one')")
 assert p.locator('#dialog input[name=price]').input_value()=='45'
 p.evaluate("closeDialog();session={refresh_token:'local'};refresh()")
 assert p.evaluate("session?.refresh_token==='local'")
 assert not errors,errors
 print('Mock admin, edit form and session recovery OK')
 if not wk:
  p.evaluate("navigator.serviceWorker.register('./sw.js').then(()=>navigator.serviceWorker.ready).then(()=>true)")
  p.wait_for_function('!!navigator.serviceWorker.controller')
  p.context.set_offline(True)
  p.goto(url+'index.html?shop=test')
  p.wait_for_function("selected==='test'")
  assert not errors,errors
  print('Offline PWA shell and cached store OK')
 b.close()
