package com.argus.rag.college;

import com.argus.rag.common.exception.BusinessException;
import org.springframework.stereotype.Service;
import org.springframework.web.util.HtmlUtils;
import javax.net.ssl.*;
import java.net.*;
import java.io.*;
import java.nio.charset.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.regex.*;
import java.util.concurrent.atomic.AtomicReference;
import java.util.zip.*;

/** DNS addresses are checked and pinned to the actual socket, including every redirect. */
@Service
public class PublicNoticeFetcher {
    static final int MAX_BODY=2*1024*1024;
    private final Semaphore slots=new Semaphore(2);
    public record NoticeLink(String title,String url) {}
    public record Page(String url,String title,String publishedAt,String body,List<NoticeLink> links) {
        public Page(String url,String title,String publishedAt,String body){this(url,title,publishedAt,body,List.of());}
    }
    public Page fetch(String url) {
        if(!slots.tryAcquire())throw new BusinessException("官网抓取正在处理，请稍后重试或直接粘贴原文。");
        var active=new AtomicReference<Socket>();
        var executor=Executors.newVirtualThreadPerTaskExecutor();
        try {
            var task=executor.submit(()->{try{return request(url,active);}finally{close(active.getAndSet(null));slots.release();}});
            try{return task.get(12,TimeUnit.SECONDS);}
            catch(ExecutionException failed){
                Throwable cause=failed.getCause();
                String reason=cause instanceof SocketTimeoutException?"网页响应超时":cause.getMessage();
                throw new BusinessException("抓取失败："+(reason==null?"无法读取公开正文":reason)+"。可直接复制正文或 Ctrl+V 贴截图。");
            } catch(TimeoutException failed){task.cancel(true);close(active.getAndSet(null));throw new BusinessException("抓取超过12秒，已停止连接。可直接复制正文或 Ctrl+V 贴截图。");}
            catch(InterruptedException failed){Thread.currentThread().interrupt();task.cancel(true);close(active.getAndSet(null));throw new BusinessException("抓取已取消");}
        } finally {executor.shutdownNow();}
    }
    private static void close(Socket socket){if(socket!=null)try{socket.close();}catch(IOException ignored){}}
    static URI checkedUri(String raw) {
        try {
            var uri=URI.create(raw);
            if(raw.length()>2048||!Set.of("http","https").contains(uri.getScheme())||uri.getHost()==null||uri.getUserInfo()!=null||uri.getFragment()!=null||
                (uri.getPort()!=-1&&uri.getPort()!=(uri.getScheme().equals("https")?443:80)))throw new IllegalArgumentException();
            return uri;
        }catch(Exception e){throw new IllegalArgumentException("只支持公开 HTTP/HTTPS 网页地址");}
    }
    static boolean publicAddress(InetAddress ip) {
        if(ip.isAnyLocalAddress()||ip.isLoopbackAddress()||ip.isSiteLocalAddress()||ip.isLinkLocalAddress()||ip.isMulticastAddress())return false;
        byte[] b=ip.getAddress();int a=b[0]&255,c=b[1]&255;
        if(b.length==4)return a!=0&&a!=10&&a!=127&&a<224&&!(a==100&&c>=64&&c<=127)&&!(a==169&&c==254)&&!(a==172&&c>=16&&c<=31)&&!(a==192&&(c==168||c==0||c==2))&&!(a==198&&(c==18||c==19||c==51))&&!(a==203&&c==0);
        // IPv6 global unicast only; excludes ULA/link-local/mapped/unspecified and documentation.
        return (a&0xe0)==0x20&&!(a==0x20&&c==2)&&!(a==0x20&&c==1&&(b[2]&255)==0&&(b[3]&255)==0)&&!(a==0x20&&c==1&&(b[2]&255)==0x0d&&(b[3]&255)==0xb8);
    }
    private Page request(String input,AtomicReference<Socket> active)throws Exception {
        URI uri=checkedUri(input);long end=System.nanoTime()+TimeUnit.SECONDS.toNanos(12);
        for(int redirects=0;redirects<=3;redirects++) {
            InetAddress[] addresses=InetAddress.getAllByName(uri.getHost());
            if(addresses.length==0||Arrays.stream(addresses).anyMatch(ip->!publicAddress(ip)))throw new IOException("非公网地址");
            String host=uri.getHost();if(host.startsWith("["))host=host.substring(1,host.length()-1);
            int port=uri.getScheme().equals("https")?443:80;
            try(Socket plain=new Socket()) {
                active.set(plain);
                remaining(end);
                plain.connect(new InetSocketAddress(addresses[0],port),remaining(end));plain.setSoTimeout(remaining(end));
                Socket connection=plain;
                if(port==443){var ssl=(SSLSocket)((SSLSocketFactory)SSLSocketFactory.getDefault()).createSocket(plain,host,port,true);var params=ssl.getSSLParameters();params.setEndpointIdentificationAlgorithm("HTTPS");if(!host.contains(":"))params.setServerNames(List.of(new SNIHostName(host)));ssl.setSSLParameters(params);ssl.setSoTimeout(remaining(end));ssl.startHandshake();connection=ssl;}
                try(Socket socket=connection){
                    String path=uri.getRawPath();if(path==null||path.isEmpty())path="/";if(uri.getRawQuery()!=null)path+="?"+uri.getRawQuery();
                    if(path.contains("\r")||path.contains("\n"))throw new IOException();
                    socket.getOutputStream().write(("GET "+path+" HTTP/1.1\r\nHost: "+uri.getRawAuthority()+"\r\nUser-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36\r\nAccept: text/html,text/plain\r\nAccept-Language: zh-CN,zh;q=0.9\r\nAccept-Encoding: gzip, deflate, identity\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.US_ASCII));
                    var in=new BufferedInputStream(socket.getInputStream());int[] headerBytes={0};String status=line(in,headerBytes);String[] parts=status.split(" ");if(parts.length<2)throw new IOException();int code=Integer.parseInt(parts[1]);
                    var headers=new HashMap<String,String>();String h;while(!(h=line(in,headerBytes)).isEmpty()){int colon=h.indexOf(':');if(colon>0)headers.put(h.substring(0,colon).toLowerCase(Locale.ROOT),h.substring(colon+1).strip());}
                    if(Set.of(301,302,303,307,308).contains(code)){uri=checkedUri(uri.resolve(headers.getOrDefault("location","")).toString());continue;}
                    if(code!=200)throw new IOException(code==403?"网站拒绝自动访问（HTTP 403）":code==404?"网页不存在（HTTP 404），请检查通知详情链接":"网站返回 HTTP "+code);
                    String type=headers.getOrDefault("content-type","").toLowerCase(Locale.ROOT);if(!type.contains("text/html")&&!type.contains("text/plain"))throw new IOException("链接不是 HTML/文本正文，请下载附件后上传");
                    var body=new ByteArrayOutputStream();String transfer=headers.getOrDefault("transfer-encoding","");
                    if(transfer.equalsIgnoreCase("chunked")){
                        while(true){socket.setSoTimeout(remaining(end));String size=line(in,new int[]{0});int n=Integer.parseInt(size.split(";",2)[0].strip(),16);if(n<0||n>MAX_BODY-body.size())throw new IOException("正文超限");if(n==0)break;read(in,body,n,socket,end);if(in.read()!='\r'||in.read()!='\n')throw new IOException();}
                    }else {String length=headers.get("content-length");if(length!=null){long n=Long.parseLong(length);if(n<0||n>MAX_BODY)throw new IOException("正文超限");read(in,body,(int)n,socket,end);}else {byte[] buf=new byte[8192];int n;while(true){socket.setSoTimeout(remaining(end));n=in.read(buf);if(n<0)break;if(n>MAX_BODY-body.size())throw new IOException("正文超限");body.write(buf,0,n);}}}
                    byte[] bytes=decode(body.toByteArray(),headers.getOrDefault("content-encoding","identity"));String head=new String(bytes,0,Math.min(bytes.length,4096),StandardCharsets.ISO_8859_1);var charset=Pattern.compile("charset\\s*=\\s*[\"']?([a-zA-Z0-9_-]+)",Pattern.CASE_INSENSITIVE).matcher(type+" "+head);Charset encoding=StandardCharsets.UTF_8;if(charset.find()){String name=charset.group(1);encoding=Charset.forName(name.equalsIgnoreCase("gb2312")?"GBK":name);}
                    return extract(uri.toString(),new String(bytes,encoding));
                }
            }
        }
        throw new IOException("跳转次数过多");
    }
    static byte[] decode(byte[] bytes,String coding)throws IOException {
        if(bytes.length>MAX_BODY)throw new IOException("压缩正文超限");
        String encoding=coding.strip().toLowerCase(Locale.ROOT);
        if(encoding.isEmpty()||encoding.equals("identity"))return bytes;
        InputStream stream;
        Inflater inflater=null;
        var raw=new ByteArrayInputStream(bytes);
        if(encoding.equals("gzip"))stream=new GZIPInputStream(raw);
        else if(encoding.equals("deflate")){
            boolean zlib=bytes.length>=2&&(bytes[0]&15)==8&&(((bytes[0]&255)*256+(bytes[1]&255))%31==0);
            inflater=new Inflater(!zlib);stream=new InflaterInputStream(raw,inflater);
        }else throw new IOException("不支持的正文压缩编码");
        try(stream;var out=new ByteArrayOutputStream()){
            byte[] buf=new byte[8192];int n;
            while((n=stream.read(buf))!=-1){if(Thread.currentThread().isInterrupted())throw new IOException("抓取已取消");if(n>MAX_BODY-out.size())throw new IOException("解压后正文超限");out.write(buf,0,n);}
            return out.toByteArray();
        }finally{if(inflater!=null)inflater.end();}
    }
    private static int remaining(long end)throws IOException{long ms=TimeUnit.NANOSECONDS.toMillis(end-System.nanoTime());if(ms<=0||Thread.currentThread().isInterrupted())throw new IOException("超时");return (int)Math.min(ms,12000);}
    private static void read(InputStream in,ByteArrayOutputStream out,int count,Socket socket,long end)throws IOException{byte[] b=new byte[8192];while(count>0){socket.setSoTimeout(remaining(end));int n=in.read(b,0,Math.min(count,b.length));if(n<0)throw new EOFException();out.write(b,0,n);count-=n;}}
    private static String line(InputStream in,int[] total)throws IOException{var out=new ByteArrayOutputStream();int c;while((c=in.read())!=-1){if(++total[0]>32768||out.size()>8192)throw new IOException("头部超限");if(c=='\n')return out.toString(StandardCharsets.ISO_8859_1).stripTrailing();out.write(c);}throw new EOFException();}
    static List<NoticeLink> noticeLinks(String url,String html) {
        URI base=checkedUri(url);
        var found=new LinkedHashMap<String,NoticeLink>();
        var articles=new LinkedHashMap<String,NoticeLink>();
        var anchors=Pattern.compile("(?is)<a\\b([^>]*)>(.*?)</a\\s*>").matcher(html);
        var hrefPattern=Pattern.compile("(?is)\\bhref\\s*=\\s*(?:\"([^\"]*)\"|'([^']*)'|([^\\s>]+))");
        while(anchors.find()){
            var href=hrefPattern.matcher(anchors.group(1));if(!href.find())continue;
            String raw=HtmlUtils.htmlUnescape(href.group(1)!=null?href.group(1):href.group(2)!=null?href.group(2):href.group(3)).strip();
            var titleAttribute=Pattern.compile("(?is)\\btitle\\s*=\\s*(?:\"([^\"]*)\"|'([^']*)')").matcher(anchors.group(1));
            String title=HtmlUtils.htmlUnescape(titleAttribute.find()?(titleAttribute.group(1)!=null?titleAttribute.group(1):titleAttribute.group(2)):anchors.group(2).replaceAll("<[^>]+>","")).replaceAll("\\s+"," ").strip();
            if(title.length()<6||title.length()>80||raw.isBlank()||raw.startsWith("#"))continue;
            try{
                URI target=checkedUri(base.resolve(raw.split("#",2)[0]).normalize().toString());
                String path=Objects.toString(target.getPath(),"");
                if(!base.getHost().equalsIgnoreCase(target.getHost())||path.isBlank()||path.equals("/")||path.matches("(?i).*\\.(pdf|docx?|xlsx?|pptx?|zip|rar|jpe?g|png|gif|svg|mp4)$"))continue;
                var link=new NoticeLink(title,target.toString());
                if(found.size()<15)found.putIfAbsent(target.toString(),link);
                if(articles.size()<15&&path.matches("(?i).*(?:/(?:info|news|notice|article|content)/|[0-9]{3,}).*"))articles.putIfAbsent(target.toString(),link);
            }catch(IllegalArgumentException ignored){/* Unsafe or non-web links are never offered for fetching. */}
        }
        return List.copyOf(articles.size()>=2?articles.values():found.values());
    }
    private static String articleFragment(String html) {
        var start=Pattern.compile("(?is)<([a-z][a-z0-9]*)\\b[^>]*(?:class|id)=[\"'][^\"']*(?:v_news_content|news-content|article-content|vsb_content|wp_articlecontent|TRS_Editor)[^\"']*[\"'][^>]*>").matcher(html);
        if(!start.find())return null;
        String tag=start.group(1);int depth=1;
        var tokens=Pattern.compile("(?is)<(/?)"+Pattern.quote(tag)+"\\b[^>]*>").matcher(html);
        tokens.region(start.end(),html.length());
        while(tokens.find()){
            if(tokens.group(1).equals("/"))depth--;else if(!tokens.group().endsWith("/>"))depth++;
            if(depth==0)return html.substring(start.end(),tokens.start());
        }
        return null;
    }
    static Page extract(String url,String html) {
        var title=Pattern.compile("(?is)<title[^>]*>(.*?)</title>").matcher(html);String name=title.find()?HtmlUtils.htmlUnescape(title.group(1).replaceAll("<[^>]+>","")).strip():"公开通知";
        var date=Pattern.compile("(?:发布时间|发布日期|发布于)[^0-9]{0,50}(20[0-9]{2}[-年/][0-9]{1,2}[-月/][0-9]{1,2})").matcher(html);String published=date.find()?date.group(1):"需核实";
        String clean=html.replaceAll("(?is)<!--.*?-->","").replaceAll("(?is)<(script|style|nav|header|footer)\\b[^>]*>.*?</\\1\\s*>","");
        boolean detailPage=Pattern.compile("(?is)<article\\b|(?:class|id)=[\"'][^\"']*(?:v_news_content|news-content|article-content|vsb_content|wp_articlecontent|TRS_Editor)").matcher(clean).find();
        String article=articleFragment(clean);if(article!=null)clean=article;
        var main=Pattern.compile("(?is)<(?:article|main)\\b[^>]*>(.*?)</(?:article|main)>").matcher(clean);if(main.find())clean=main.group(1);
        List<NoticeLink> links=noticeLinks(url,clean);
        if(detailPage)links=List.of();
        String text=HtmlUtils.htmlUnescape(clean.replaceAll("(?i)</(?:p|div|li|h[1-6]|tr)>|<br[^>]*>","\n").replaceAll("<[^>]+>","")).replace('\u00a0',' ').replaceAll("[\\t ]+"," ").replaceAll("\\n[\\t ]*\\n+","\n\n").strip();
        if(text.isBlank())throw new IllegalArgumentException("无公开正文");if(text.length()>30000)text=text.substring(0,30000)+"\n【正文过长，已截取；请检查原网页及附件】";
        return new Page(url,name.substring(0,Math.min(name.length(),200)),published,text,links.size()>=2?links:List.of());
    }
}
