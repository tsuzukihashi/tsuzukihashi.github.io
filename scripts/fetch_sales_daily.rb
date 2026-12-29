#!/usr/bin/env ruby
# 日別の売上レポート（全アプリが1日1ファイル）を取って、指定フォルダに <日付>.tsv で置く。
#   cd fastlane && bundle exec ruby ../scripts/fetch_sales_daily.rb <書き出し先> <開始日> <終了日>
# まだ出ていない日は「NONE <日付>」と出して飛ばす。
require 'date'
require 'net/http'
require 'zlib'
require 'stringio'
env = File.expand_path('../fastlane/.env', __dir__)
File.readlines(env, encoding: 'UTF-8').each do |l|
  k, v = l.strip.split('=', 2)
  ENV[k] = v.to_s.delete('"') if k && v && k =~ /\A[A-Z_]+\z/
end
require 'spaceship'
token = Spaceship::ConnectAPI::Token.create(
  key_id: ENV['ASC_KEY_ID'], issuer_id: ENV['ASC_ISSUER_ID'], filepath: ENV['ASC_KEY_FILEPATH'])
out, from, to = ARGV[0], Date.iso8601(ARGV[1]), Date.iso8601(ARGV[2])
threads = (from..to).map do |day|
  Thread.new do
    uri = URI('https://api.appstoreconnect.apple.com/v1/salesReports')
    uri.query = URI.encode_www_form('filter[frequency]' => 'DAILY', 'filter[reportType]' => 'SALES',
                                    'filter[reportSubType]' => 'SUMMARY', 'filter[vendorNumber]' => ENV['VENDOR_NUMBER'],
                                    'filter[reportDate]' => day.to_s)
    res = Net::HTTP.get_response(uri, 'Authorization' => "Bearer #{token.text}", 'Accept' => 'application/a-gzip')
    if res.code == '200'
      File.binwrite(File.join(out, "#{day}.tsv"), Zlib::GzipReader.new(StringIO.new(res.body)).read)
      puts "OK #{day}"
    elsif res.code == '404'
      puts "NONE #{day}"
    else
      abort "HTTP #{res.code} #{day} #{res.body[0, 300]}"
    end
  end
end
threads.each(&:join)
