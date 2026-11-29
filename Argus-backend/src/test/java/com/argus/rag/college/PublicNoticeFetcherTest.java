package com.argus.rag.college;
import java.net.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
class PublicNoticeFetcherTest {
 @Test void blocksInternalAndReservedAddresses()throws Exception{for(String host:new String[]{"127.0.0.1","10.0.0.1","192.168.1.1","172.16.1.1","169.254.169.254","100.64.1.1","::1","fc00::1","fe80::1","::ffff:127.0.0.1","2001:db8::1"})assertFalse(PublicNoticeFetcher.publicAddress(InetAddress.getByName(host)),host);assertTrue(PublicNoticeFetcher.publicAddress(InetAddress.getByName("8.8.8.8")));}
 @Test void rejectsSchemesCredentialsAndPorts(){for(String s:new String[]{"file:///etc/passwd","ftp://example.com/","http://user:pass@example.com/","http://example.com:10001/","https://example.com/#fragment"})assertThrows(IllegalArgumentException.class,()->PublicNoticeFetcher.checkedUri(s));assertEquals("example.com",PublicNoticeFetcher.checkedUri("https://example.com/notice").getHost());}
 @Test void cleanTextRetainsParagraphsAndDate(){var p=PublicNoticeFetcher.extract("https://example.com","<title>通知 &amp; 申请</title><nav>导航</nav><article><p>发布时间：2026年11月28日</p><p>提交成绩单</p><script>alert(1)</script><p>见附件1</p></article>");assertEquals("通知 & 申请",p.title());assertTrue(p.body().contains("提交成绩单\n"));assertFalse(p.body().contains("alert"));assertFalse(p.body().contains("导航"));assertEquals("2026年11月28",p.publishedAt());}

 @Test void decompressesGzipAndBothDeflateFormats()throws Exception{
   byte[] original="公开通知正文".getBytes(java.nio.charset.StandardCharsets.UTF_8);
   var gzip=new java.io.ByteArrayOutputStream();try(var zip=new java.util.zip.GZIPOutputStream(gzip)){zip.write(original);}
   assertArrayEquals(original,PublicNoticeFetcher.decode(gzip.toByteArray(),"gzip"));
   for(boolean raw:new boolean[]{false,true}){
    var out=new java.io.ByteArrayOutputStream();var deflater=new java.util.zip.Deflater(6,raw);
    try(var zip=new java.util.zip.DeflaterOutputStream(out,deflater)){zip.write(original);}finally{deflater.end();}
    assertArrayEquals(original,PublicNoticeFetcher.decode(out.toByteArray(),"deflate"));
   }
 }
 @Test void rejectsDecompressionBombAndUnknownEncoding()throws Exception{
   var out=new java.io.ByteArrayOutputStream();try(var gzip=new java.util.zip.GZIPOutputStream(out)){gzip.write(new byte[PublicNoticeFetcher.MAX_BODY+1]);}
   assertThrows(java.io.IOException.class,()->PublicNoticeFetcher.decode(out.toByteArray(),"gzip"));
   assertThrows(java.io.IOException.class,()->PublicNoticeFetcher.decode(new byte[0],"br"));
 }
 @Test void unsafeFetchHasHelpfulFailureAndReleasesPermit(){var fetcher=new PublicNoticeFetcher();for(int i=0;i<4;i++){var error=assertThrows(com.argus.rag.common.exception.BusinessException.class,()->fetcher.fetch("http://127.0.0.1/"));assertTrue(error.getMessage().contains("非公网"));}}

 @Test void extractsBoundedSameHostListAndNormalizesRelativeUrls(){
  StringBuilder html=new StringBuilder("<title>通知公告</title><nav><a href='/menu'>这是导航菜单内容</a></nav><main><ul>");
  for(int i=0;i<20;i++)html.append("<li><a href='../info/"+i+".htm#top'>学院公开通知标题"+i+"</a></li>");
  html.append("<a href='https://evil.example/notice'>外站不可引用公告标题</a><a href='javascript:alert(1)'>脚本不可引用公告标题</a><a href='/file.pdf'>这里是附件不可引用</a><a href='../info/0.htm'>重复链接不会再添加</a></ul></main>");
  var page=PublicNoticeFetcher.extract("https://college.example/index/list.htm",html.toString());
  assertEquals(15,page.links().size());assertEquals("https://college.example/info/0.htm",page.links().getFirst().url());
  assertTrue(page.links().stream().allMatch(link->link.url().startsWith("https://college.example/info/")));
 }
 @Test void rejectsUnsafeLinksAndDeduplicatesBeforeOfferingList(){
  var links=PublicNoticeFetcher.noticeLinks("https://college.example/list", "<a href='/info/1'>有效通知标题一</a><a href='/info/1#abc'>同条通知另一标题</a><a href='//evil.example/news'>站外通知标题不可用</a><a href='https://college.example:10001/news'>受限端口不可引用</a><a href='/file.pdf'>附件文件不当正文</a><a href='#here'>页面内部锚点跳转</a><a href='/short'>短题</a>");
  assertEquals(1,links.size());
 }
 @Test void articleRelatedLinksDoNotReplaceFullBodyWithAList(){
  String html="<title>学院报名通知</title><article><p>发布时间：2026年11月29日</p><p>请于十二月提交申请表。完整申请说明与资格保留。</p><a href='/1'>相关阅读公告一号</a><a href='/2'>相关阅读公告二号</a><a href='/3'>相关阅读公告三号</a></article>";
  var page=PublicNoticeFetcher.extract("https://college.example/info/current.htm",html);assertTrue(page.links().isEmpty());assertTrue(page.body().contains("完整申请说明与资格保留"));
 }

 @Test void prefersArticleLinksAndTitleAttributeOverPortalNavigationAndLongExcerpts(){
  String html="<div><a href='/about/team.htm'>基础与实验教学部门</a><a href='/about/teachers.htm'>全部教师介绍名单</a><a href='/info/1.htm' title='学院报名通知一号'>一号标题"+"长摘要".repeat(50)+"</a><a href='/info/2.htm' title='学院报名通知二号'>二号标题"+"长摘要".repeat(50)+"</a><a href='/info/3.htm' title='学院报名通知三号'>三号标题"+"长摘要".repeat(50)+"</a></div>";
  var page=PublicNoticeFetcher.extract("https://college.example/list.htm",html);assertEquals(3,page.links().size());assertEquals("学院报名通知一号",page.links().getFirst().title());
 }

 @Test void nestedUniversityArticleKeepsBodyButDropsSurroundingMenus(){
  var page=PublicNoticeFetcher.extract("https://college.example/info/1.htm","<div>菜单不应成为正文</div><div class='v_news_content'><p>第一段申请要求</p><div><p>嵌套第二段材料要求</p></div><p>最后一段截止时间</p></div><div>相关阅读不应成为正文</div>");
  assertTrue(page.body().contains("嵌套第二段材料要求"));assertTrue(page.body().contains("最后一段截止时间"));assertFalse(page.body().contains("菜单"));assertFalse(page.body().contains("相关阅读"));assertTrue(page.links().isEmpty());
 }
}
