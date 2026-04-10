import json
import urllib.request
import re
import sys
import os
import time
import hashlib

def extract_post_id(url):
    # Dò tìm ID bài viết ở cuối URL
    # Bỏ qua query params (?) hoặc hash fragments (#)
    url = url.split('?')[0].split('#')[0]
    
    match = re.search(r'/p/([a-f0-9]+)', url)
    if match: return match.group(1)
    
    match = re.search(r'-([a-f0-9]{8,12})/?$', url)
    if match: return match.group(1)
    
    return None

def fetch_graphql(url):
    post_id = extract_post_id(url)
    if not post_id:
        print("[!] Could not extract Post ID from URL.")
        return

    print(f"[*] Extracted Post ID: {post_id}")
    print(f"[*] Spoofing Android & YandexBot to hit Medium's API...")
    
    # 1. Chuẩn bị Header giả danh nhân phẩm (Sao chép 1:1 từ Freedium Source)
    random_hash = hashlib.sha256(str(time.time()).encode()).hexdigest()
    headers = {
        "X-APOLLO-OPERATION-ID": random_hash,
        "X-APOLLO-OPERATION-NAME": "FullPostQuery",
        "Accept": "multipart/mixed; deferSpec=20220824, application/json, application/json",
        "Accept-Language": "en-US",
        "X-Obvious-CID": "android",
        "X-Xsrf-Token": "1",
        "X-Client-Date": str(int(time.time() * 1000)),
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 15_4_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1 (compatible; YandexMobileBot/3.0;",
        "Cache-Control": "public, max-age=-1",
        "Content-Type": "application/json",
        "Connection": "Keep-Alive",
    }
    
    # 2. Ráp cái Payload siêu khủng (Query định nghĩa hàng tỷ cái Fragments của Medium)
    graphql_query = "query FullPostQuery($postId: ID!, $postMeteringOptions: PostMeteringOptions) { post(id: $postId) { __typename id ...FullPostData } meterPost(postId: $postId, postMeteringOptions: $postMeteringOptions) { __typename ...MeteringInfoData } }  fragment UserFollowData on User { id socialStats { followingCount followerCount } viewerEdge { isFollowing } }  fragment NewsletterData on NewsletterV3 { id viewerEdge { id isSubscribed } }  fragment UserNewsletterData on User { id newsletterV3 { __typename ...NewsletterData } }  fragment ImageMetadataData on ImageMetadata { id originalWidth originalHeight focusPercentX focusPercentY alt }  fragment CollectionFollowData on Collection { id subscriberCount viewerEdge { isFollowing } }  fragment CollectionNewsletterData on Collection { id newsletterV3 { __typename ...NewsletterData } }  fragment BylineData on Post { id readingTime creator { __typename id imageId username name bio tippingLink viewerEdge { isUser } ...UserFollowData ...UserNewsletterData } collection { __typename id name avatar { __typename id ...ImageMetadataData } ...CollectionFollowData ...CollectionNewsletterData } isLocked firstPublishedAt latestPublishedVersion }  fragment ResponseCountData on Post { postResponses { count } }  fragment InResponseToPost on Post { id title creator { name } clapCount responsesCount isLocked }  fragment PostVisibilityData on Post { id collection { viewerEdge { isEditor canEditPosts canEditOwnPosts } } creator { id } isLocked visibility }  fragment PostMenuData on Post { id title creator { __typename ...UserFollowData } collection { __typename ...CollectionFollowData } }  fragment PostMetaData on Post { __typename id title visibility ...ResponseCountData clapCount viewerEdge { clapCount } detectedLanguage mediumUrl readingTime updatedAt isLocked allowResponses isProxyPost latestPublishedVersion isSeries firstPublishedAt previewImage { id } inResponseToPostResult { __typename ...InResponseToPost } inResponseToMediaResource { mediumQuote { startOffset endOffset paragraphs { text type markups { type start end anchorType } } } } inResponseToEntityType canonicalUrl collection { id slug name shortDescription avatar { __typename id ...ImageMetadataData } viewerEdge { isFollowing isEditor canEditPosts canEditOwnPosts isMuting } } creator { id isFollowing name bio imageId mediumMemberAt twitterScreenName viewerEdge { isBlocking isMuting isUser } } previewContent { subtitle } pinnedByCreatorAt ...PostVisibilityData ...PostMenuData }  fragment LinkMetadataList on Post { linkMetadataList { url alts { type url } } }  fragment MediaResourceData on MediaResource { id iframeSrc thumbnailUrl iframeHeight iframeWidth title }  fragment IframeData on Iframe { iframeHeight iframeWidth mediaResource { __typename ...MediaResourceData } }  fragment MarkupData on Markup { name type start end href title rel type anchorType userId creatorIds }  fragment CatalogSummaryData on Catalog { id name description type visibility predefined responsesLocked creator { id name username imageId bio viewerEdge { isUser } } createdAt version itemsLastInsertedAt postItemsCount }  fragment CatalogPreviewData on Catalog { __typename ...CatalogSummaryData id itemsConnection(pagingOptions: { limit: 10 } ) { items { entity { __typename ... on Post { id previewImage { id } } } } paging { count } } }  fragment MixtapeMetadataData on MixtapeMetadata { mediaResourceId href thumbnailImageId mediaResource { mediumCatalog { __typename ...CatalogPreviewData } } }  fragment ParagraphData on Paragraph { id name href text iframe { __typename ...IframeData } layout markups { __typename ...MarkupData } metadata { __typename ...ImageMetadataData } mixtapeMetadata { __typename ...MixtapeMetadataData } type hasDropCap dropCapImage { __typename ...ImageMetadataData } codeBlockMetadata { lang mode } }  fragment QuoteData on Quote { id postId userId startOffset endOffset paragraphs { __typename id ...ParagraphData } quoteType }  fragment HighlightsData on Post { id highlights { __typename ...QuoteData } }  fragment PostFooterCountData on Post { __typename id clapCount viewerEdge { clapCount } ...ResponseCountData responsesLocked mediumUrl title collection { id viewerEdge { isMuting isFollowing } } creator { id viewerEdge { isMuting isFollowing } } }  fragment TagNoViewerEdgeData on Tag { id normalizedTagSlug displayTitle followerCount postCount }  fragment VideoMetadataData on VideoMetadata { videoId previewImageId originalWidth originalHeight }  fragment SectionData on Section { name startIndex textLayout imageLayout videoLayout backgroundImage { __typename ...ImageMetadataData } backgroundVideo { __typename ...VideoMetadataData } }  fragment PostBodyData on RichText { sections { __typename ...SectionData } paragraphs { __typename id ...ParagraphData } }  fragment FullPostData on Post { __typename ...BylineData ...PostMetaData ...LinkMetadataList ...HighlightsData ...PostFooterCountData tags { __typename id ...TagNoViewerEdgeData } content(postMeteringOptions: $postMeteringOptions) { bodyModel { __typename ...PostBodyData } validatedShareKey } }  fragment MeteringInfoData on MeteringInfo { maxUnlockCount unlocksRemaining postIds }"
    
    payload = {
        "operationName": "FullPostQuery",
        "variables": {
            "postId": post_id,
            "postMeteringOptions": {}
        },
        "query": graphql_query
    }
    
    payload_bytes = json.dumps(payload).encode('utf-8')
    
    # 3. Kích nổ Request 
    api_endpoint = "https://medium.com/_/graphql"
    req = urllib.request.Request(api_endpoint, data=payload_bytes, headers=headers, method='POST')
    
    try:
        response = urllib.request.urlopen(req)
        raw_json_response = response.read().decode('utf-8')
        
        # Pretty print file JSON về cho đại ca chiêm ngưỡng
        parsed_json = json.loads(raw_json_response)
        
        outfile = f"GraphQL_Dump_{post_id}.json"
        with open(outfile, 'w', encoding='utf-8') as f:
            json.dump(parsed_json, f, indent=4, ensure_ascii=False)
            
        print(f"\n[+] BINGO! Successfully scraped the GraphQL API.")
        print(f"[+] Raw JSON saved to: {os.path.abspath(outfile)}")
        
    except Exception as e:
        print(f"\n[!] Mission Failed: {e}")
        try:
            error_body = e.read().decode('utf-8')
            print("Server response:", error_body)
        except: pass

if __name__ == "__main__":
    if len(sys.argv) > 1:
        target_url = sys.argv[1]
    else:
        target_url = input("Đưa link Medium cho con bot này cắn: ").strip()
        
    if target_url:
        fetch_graphql(target_url)
    else:
        print("Link lỗi mẹ rồi.")
