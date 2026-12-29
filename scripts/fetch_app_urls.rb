#!/usr/bin/env ruby
# 公開中の全アプリについて、ASC に登録した「マーケティングURL（LP）」と「サポートURL」を
# assets/data/app_urls.json に書き出す。トップのアプリのシートが使う。
#   cd fastlane && bundle exec ruby ../scripts/fetch_app_urls.rb
require 'json'
env = File.expand_path('../fastlane/.env', __dir__)
File.readlines(env, encoding: 'UTF-8').each do |l|
  k, v = l.strip.split('=', 2)
  ENV[k] = v.to_s.delete('"') if k && v && k =~ /\A[A-Z_]+\z/
end
require 'spaceship'
Spaceship::ConnectAPI.token = Spaceship::ConnectAPI::Token.create(
  key_id: ENV['ASC_KEY_ID'], issuer_id: ENV['ASC_ISSUER_ID'], filepath: ENV['ASC_KEY_FILEPATH'])

# Notion の公開先を変えたので、ASC に残っている古いドメインは開けない（2026-12-07 確認）。同じページは新しいドメインにある
moved = ->(url) { url&.sub('//panoramic-clematis-d8b.notion.site', '//tsuzuki817.notion.site') }

path = File.expand_path('../assets/data/app_urls.json', __dir__)
previous = File.exist?(path) ? JSON.parse(File.read(path, encoding: 'UTF-8')) : {}
public_path = File.expand_path('../assets/data/apps_public.json', __dir__)
listed = JSON.parse(File.read(public_path, encoding: 'UTF-8'))['apps']

# 新しいアプリと、版が上がったアプリだけ ASC に聞く（URL は版を出し直さないと変わらない）
out = {}
listed.each_with_index do |info, i|
  id = info['app_store_url'][%r{/id(\d+)}, 1]
  released = info['current_version_release_date']
  old = previous[id]
  if old && (old['checked'].nil? || old['checked'] == released)
    out[id] = old.merge('checked' => released)
    next
  end
  app = Spaceship::ConnectAPI::App.get(app_id: id)
  v = app.get_live_app_store_version
  next unless v
  locs = v.get_app_store_version_localizations
  pick = ->(code) { locs.find { |x| x.locale == code } }
  ja = pick.('ja') || locs.first
  en = pick.('en-US') || pick.('en-GB') || ja
  out[id] = {
    'bundle_id' => app.bundle_id,
    'marketing_url' => { 'ja' => moved.(ja&.marketing_url), 'en' => moved.(en&.marketing_url) },
    'support_url' => { 'ja' => moved.(ja&.support_url), 'en' => moved.(en&.support_url) },
    'checked' => released
  }
  $stderr.puts "#{i + 1}/#{listed.size} #{app.name}"
end
File.write(path, JSON.pretty_generate(out) + "\n")
puts "wrote #{out.size} apps -> #{path}"
