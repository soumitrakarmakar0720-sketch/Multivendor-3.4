import os, hashlib, secrets, requests
from decimal import Decimal
from flask import render_template, url_for, abort

def enabled():
    return os.getenv('PAYU_ENABLED','false').lower()=='true' and bool(os.getenv('PAYU_KEY') and os.getenv('PAYU_SALT'))
def cashfree_enabled():
    return os.getenv('CASHFREE_ENABLED','true').lower()=='true'
def digest(s): return hashlib.sha512(s.encode()).hexdigest()
def checkout(oid, amount, name, phone, email, callback):
    if not enabled(): abort(503)
    key=os.environ['PAYU_KEY']; salt=os.environ['PAYU_SALT']
    fields=dict(key=key,txnid=oid,amount=format(Decimal(amount),'.2f'),productinfo='OWL STORE payment',firstname=name,email=email or 'owl.manager.0720@gmail.com',phone=phone,surl=callback,furl=callback)
    fields['hash']=digest('|'.join([fields[k] for k in ('key','txnid','amount','productinfo','firstname','email')]+['']*10+[salt]))
    return render_template('payu_hosted.html',fields=fields,endpoint='https://secure.payu.in/_payment' if os.getenv('PAYU_ENV')=='production' else 'https://test.payu.in/_payment')
def verify(oid):
    key=os.environ['PAYU_KEY']; salt=os.environ['PAYU_SALT']; command='verify_payment'
    endpoint='https://info.payu.in/merchant/postservice.php?form=2' if os.getenv('PAYU_ENV')=='production' else 'https://test.payu.in/merchant/postservice.php?form=2'
    r=requests.post(endpoint,data=dict(key=key,command=command,var1=oid,hash=digest('|'.join([key,command,oid,salt]))),timeout=15); r.raise_for_status()
    d=r.json().get('transaction_details',{}).get(oid,{})
    if d.get('txnid')==oid and d.get('status')=='success' and d.get('unmappedstatus')=='captured' and d.get('mihpayid'):
        return Decimal(str(d['amt'])),str(d['mihpayid'])
    return None
