# Kịch bản: V2 "Story", bản 10 phút có bảng kết quả (tiếng Việt, ~10:07 ở tốc độ ~229 âm tiết/phút)

## Slide 1 - Title  [0:00-0:18, 18 s]
Xin chào mọi người. Tôi là Lê Như Quỳnh. Hôm nay tôi xin trình bày nghiên cứu của nhóm về phân loại ảnh MRI não hiệu quả với các mô hình dưới 1 triệu tham số, và phương pháp suy luận dẫn hướng bởi tính nhất quán đa tỷ lệ. Mã nguồn và các mô hình đã huấn luyện có trên trang GitHub của nhóm.

[click]

## Slide 2 - What does the model do?  [0:18-0:24, 6 s]
Đầu vào là một lát cắt MRI như ảnh này. Mô hình phải xếp nó vào một trong bốn lớp ở bên phải.

[click]

## Slide 3 - Where does it run?  [0:24-0:40, 16 s]
Và mô hình phải chạy ngay trên máy tính của bệnh viện, thường chỉ có CPU, không có GPU. Đưa ảnh lên đám mây thì vướng quyền riêng tư và cần đường truyền ổn định. Trong khi đó, trên một luồng CPU, ResNet-50 chỉ xử lý được khoảng 15 ảnh mỗi giây.

[click]

## Slide 4 - What is missing?  [0:40-1:02, 22 s]
Các CNN lớn như ResNet-50 và VGG-16 có hàng chục triệu tham số, và trên Nickparvar chúng đã đạt khoảng 97,5 đến 100 phần trăm. Phần lớn mạng nhẹ có từ 2 đến 20 triệu tham số. Còn vùng dưới 1 triệu, màu xanh, gần như chưa được nghiên cứu cho ảnh MRI não.

[click]

## Slide 5 - What do we contribute?  [1:02-1:24, 22 s]
Vì vậy, nghiên cứu có ba đóng góp. Thứ nhất, một benchmark các mô hình dưới 1 triệu tham số so với các mô hình lớn, đo cả độ chính xác lẫn độ trễ trên CPU đơn luồng. Thứ hai, phân tích vì sao mô hình nhỏ dùng tích chập giãn nở bị giảm độ chính xác khi tỷ lệ ảnh thay đổi. Thứ ba, MCG-TTA, một quy tắc lúc suy luận chỉ nhìn lại khi mô hình chưa chắc chắn.

[click]

## Slide 6 - Which data do we use?  [1:24-1:53, 29 s]
Chúng tôi dùng hai bộ dữ liệu công khai. Nickparvar gồm 7.023 lát cắt T1 có tiêm thuốc tương phản. Với BraTS 2020, bài toán là phân độ glioma thành độ cao và độ thấp. Ảnh ghép ba chuỗi FLAIR, T1 tương phản và T2 thành ba kênh, nên trông có màu hồng và xanh. Tập kiểm tra có 56 bệnh nhân từ nhiều cơ sở, cứ khoảng bốn ca độ cao thì có một ca độ thấp.

[click]

## Slide 7 - How do we compare models?  [1:53-2:09, 16 s]
Bốn mô hình nhỏ được huấn luyện từ đầu với cùng một cấu hình. Năm mô hình lớn được tiền huấn luyện trên ImageNet rồi tinh chỉnh. Chúng tôi đo thời gian của mọi mô hình trên một luồng CPU Intel Core, batch size bằng 1. Mỗi con số là trung bình của ba lần chạy.

[click]

## Slide 8a - What is LS-Net? (the whole network)  [2:09-2:28, 19 s]
Mô hình nhỏ mà chúng tôi tập trung nhiều nhất là LS-Net, của tác giả Kyrkou. Đầu tiên, khối stem đưa lát cắt về 24 kênh. Sau đó là bốn tầng. Mỗi tầng giảm kích thước ảnh đi một nửa và tăng gấp đôi số kênh, lên tới 384. Cuối cùng, lớp pooling cho ra điểm số của từng lớp.

[click]

## Slide 8b - What is LS-Net? (one MPAC block)  [2:28-3:02, 34 s]
Mỗi tầng xếp chồng các khối như thế này, gọi là khối MPAC. Đầu vào đi vào hai nhánh, với độ giãn 1 và 2. Cả hai đều là tích chập depthwise, tức là mỗi kênh chỉ có một bộ lọc 3 nhân 3 nhỏ, nên rất ít tham số. Độ giãn kéo chín trọng số đó ra xa nhau. Với độ giãn 2, chúng phủ một vùng 5 nhân 5, nhìn rộng hơn mà không tốn thêm tham số. Một tích chập 1 nhân 1 trộn hai tỷ lệ lại, và nhánh tắt cộng đầu vào trở lại. Chia kênh ra các nhánh như vậy giúp tốn ít bộ nhớ khi chạy trên CPU.

[click]

## Slide 9a - Do we need millions of parameters? (chart)  [3:02-3:29, 27 s]
Bây giờ là kết quả trên Nickparvar. Mỗi chấm là một mô hình, trục ngang là độ trễ trên CPU, trục dọc là độ chính xác. Chấm màu xanh này là LS-Net. Nó có 0,91 triệu tham số và đạt 98,29 phần trăm. Tức là kém ResNet-50 chưa tới một điểm, trong khi ResNet-50 có 23,5 triệu tham số. Và LS-Net chạy nhanh hơn khoảng 6 lần.

[click]

## Slide 9b - Do we need millions of parameters? (table)  [3:29-3:39, 10 s]
Đây là số liệu chi tiết. Phía trên đường kẻ là các mô hình lớn, phía dưới là các mô hình nhỏ. Dòng này là LS-Net, chính xác nhất trong nhóm dưới 1 triệu tham số.

[click]

## Slide 10a - Do fewer FLOPs mean a faster CPU? (bars)  [3:39-4:02, 23 s]
FLOPs thường được dùng để ước lượng tốc độ. Bên trái, EfficientNet-Tiny chỉ cần khoảng một nửa số FLOPs. Bên phải, nó vẫn chậm hơn trên CPU, 16,14 so với 11,30 mili giây. Lý do là các khối bottleneck đảo ngược và squeeze-excitation chạy nối tiếp nhau, tốn thêm chi phí bộ nhớ và gọi kernel.

[click]

## Slide 10b - Do fewer FLOPs mean a faster CPU? (table)  [4:02-4:13, 11 s]
Đây là bảng đo đầy đủ. Cột tăng tốc tính so với ResNet-50. Dòng này là LS-Net, có độ trễ thấp nhất. Nên khi chạy trên CPU, chúng tôi báo cáo thời gian đo thực tế.

[click]

## Slide 11a - Which tumor is hardest? (dot plot)  [4:13-4:32, 19 s]
Tiếp theo là kết quả theo từng lớp. U tuyến yên dễ nhất, F1 trên 99,3 với mọi mô hình. Khối u này nằm ở vị trí cố định là hố yên, và có độ tương phản rõ. Meningioma khó nhất với mọi mô hình. Nó có đuôi màng cứng, có vôi hóa, và tín hiệu gần giống màng cứng bình thường.

[click]

## Slide 11b - Which tumor is hardest? (table and McNemar)  [4:32-4:49, 17 s]
Trong bảng, các ô được khoanh là của LS-Net. Chúng tôi dùng kiểm định McNemar để so LS-Net với ResNet-18 và VGG-16. Màu xanh lá là không có khác biệt có ý nghĩa, ở u tuyến yên và não bình thường. Màu xám là có khác biệt, ở meningioma.

[click]

## Slide 12a - What about harder data? (dot plot)  [4:49-5:06, 17 s]
BraTS khó hơn. Mỗi hàng là một mô hình. VGG-16 đạt F1 mức lát cắt 89,3, còn LS-Net được 82,0. LS-Net vẫn hơn ResNet-18 và MobileNet-V2. ResNet-Tiny cao hơn ở bài này, nhưng chạy chậm hơn trên CPU.

[click]

## Slide 12b - What about harder data? (table)  [5:06-5:21, 15 s]
Bảng này thêm kết quả ở mức bệnh nhân. Mỗi bệnh nhân được phân độ bằng trung bình xác suất của 25 lát cắt. Dòng này là LS-Net, với độ chính xác mức bệnh nhân 92,86 phần trăm. VGG-16 vẫn tốt nhất.

[click]

## Slide 13 - Where do the errors sit?  [5:21-5:39, 18 s]
Thanh này chia các lát cắt kiểm tra của BraTS theo xác suất lớp cao nhất mà LS-Net đưa ra. 72,4 phần trăm là tự tin, từ 0,85 trở lên. 27,6 phần trăm còn lại là chưa chắc chắn. Lỗi dự đoán dồn vào chính phần chưa chắc chắn này.

[click]

## Slide 14a - Why gated test-time augmentation? (three options)  [5:39-6:27, 48 s]
Vậy cách nào hợp với một luồng CPU? Chúng tôi muốn dự đoán ổn định hơn, mà vẫn phải chạy nhanh. Dùng mô hình lớn hơn như ResNet-50 thì chậm hơn nhiều. Ghép nhiều mô hình thì bộ nhớ và thời gian đều tăng theo. 

TTA (Test-Time Augmentation) là kỹ thuật tăng cường dữ liệu tại thời điểm kiểm thử (inference), nhằm giúp mô hình đưa ra dự đoán ổn định và đáng tin cậy hơn.

Điểm đặc biệt của TTA là: Không cần huấn luyện thêm mô hình mới, không cần tăng số lượng tham số, mà sử dụng chính mô hình đã được huấn luyện để dự đoán trên nhiều phiên bản biến đổi của cùng một ảnh.

Ý nghĩa: Muốn tăng khả năng dự đoán bằng cách sử dụng một mô hình lớn hơn, nhưng thời gian xử lý tăng đáng kể.
- Kết hợp kết quả từ nhiều mô hình khác nhau để tăng độ ổn định.
=> tốn bộ nhớ, thời gian xử lý tăng.

[click]

## Slide 14b - Why gated test-time augmentation? (the catch with full TTA)  [6:27-6:48, 21 s]
TTA đầy đủ vẫn còn hai vấn đề. 
TTA thông thường:
- Biến đổi ảnh thành nhiều phiên bản.
- Đưa tất cả vào mô hình.
- Tổng hợp các kết quả, thường bằng trung bình.

Chạy cả sáu góc nhìn của chúng tôi trên mọi lát cắt thì lát cắt nào cũng mất gấp sáu lần thời gian. Và nó biến đổi cả những ảnh rõ mà mô hình vốn đã chắc chắn, điều này có thể làm giảm độ chính xác.

[click]

## Slide 14c - Why gated test-time augmentation? (our choice)  [6:48-7:17, 29 s]
Nên chúng tôi dùng Gated TTA bổ sung một cơ chế gọi là Gating (cổng điều khiển). Thứ nhất, sàng lọc theo độ tin cậy, để chỉ lát cắt chưa chắc chắn mới phải chạy thêm. Thứ hai, chúng tôi co giãn ảnh một chút theo cả hai chiều. Tích chập giãn nở lấy mẫu trên một lưới thưa, và mạng nhỏ có ít tầng để lấp các khoảng trống đó. Nên khi tỷ lệ tổn thương thay đổi, một đường viền mỏng có thể rơi vào giữa các điểm lấy mẫu. Co giãn 10 phần trăm sẽ đưa nó về đúng các điểm.

[click]

## Slide 15a - MCG-TTA (step 1, confidence gate)  [7:17-7:27, 10 s]
Đây là MCG-TTA, gồm ba bước. Đầu tiên, LS-Net chạy một lượt. Nếu nó tự tin, chúng tôi dừng và giữ kết quả đó. Đó là phần màu xanh lá trên thanh lúc nãy.

[click]

## Slide 15b - MCG-TTA (step 2, scale probe)  [7:27-7:37, 10 s]
Nếu mô hình chưa chắc chắn, chúng tôi tạo hai ảnh co giãn, bằng 0,9 và 1,1 lần kích thước. Cùng một mạng chạy trên cả hai, nên tốn thêm hai lượt.

[click]

## Slide 15c - MCG-TTA (step 3, consistency check)  [7:37-7:52, 15 s]
Sau đó chúng tôi so ba nhãn dự đoán. Nếu cả ba giống nhau, lấy trung bình ba dự đoán. Nếu khác nhau, chúng tôi leo thang: thêm ảnh lật ngang và hai ảnh xoay cộng trừ 15 độ. Kết quả cuối cùng là trung bình của cả sáu góc nhìn.

[click]

## Slide 15d - MCG-TTA (the whole rule)  [7:52-7:56, 4 s]
Đó là toàn bộ quy tắc.

[click]

## Slide 16 - What does looking again cost?  [7:56-8:15, 19 s]
Đây là chi phí kỳ vọng, tính theo số lần so với một lượt. Lát cắt nào cũng tốn lượt đầu. Một tỷ lệ gamma số lát cắt là chưa chắc chắn, và tốn thêm các ảnh co giãn. Trong số đó, một tỷ lệ beta có nhãn không khớp, và tốn thêm các góc nhìn leo thang. Cho cả hai tỷ lệ bằng một, ta có TTA đầy đủ.

[click]

## Slide 17a - Does it work? (three numbers)  [8:15-8:41, 26 s]
Đây là kết quả trên BraTS. MCG-TTA tăng F1 mức lát cắt thêm 1,43 điểm. TTA đầy đủ tăng 3,42, nên chúng tôi được chưa tới một nửa mức đó. Nhưng chi phí chỉ bằng 1,92 lần mô hình gốc. Còn với TTA đầy đủ, recall với u độ thấp giảm xuống 9,5 trên 12 bệnh nhân. MCG-TTA giữ được 10 trên 12.

[click]

## Slide 17b - Does it work? (ablation table)  [8:41-9:00, 19 s]
Đây là bảng thí nghiệm bóc tách đứng sau các con số đó. Dòng này là MCG-TTA, nằm giữa mô hình gốc và TTA đầy đủ. Mọi người để ý F1 mức bệnh nhân. Chỉ số này không tăng. Nó giảm từ 89,33 xuống 88,15, và TTA đầy đủ còn giảm nhiều hơn.

[click]

## Slide 18a - Does it still fit a hospital CPU? (three numbers)  [9:00-9:26, 26 s]
Quay lại với CPU của bệnh viện. Có MCG-TTA, LS-Net mất 21,47 mili giây cho mỗi lát cắt. Tức là 46,6 ảnh mỗi giây, trên mức 30 FPS. Mô hình vẫn chỉ nặng 3,49 megabyte. ResNet-50 cần 89,71 megabyte, gây áp lực lên bộ nhớ đệm, còn LS-Net nằm gọn trong bộ đệm L3.

[click]

## Slide 18b - Does it still fit a hospital CPU? (table)  [9:26-9:44, 18 s]
Đây là ba mô hình đặt cạnh nhau. Dòng này là LS-Net có MCG-TTA. Nó chạy nhanh gấp 3,16 lần ResNet-50. Độ chính xác mức bệnh nhân là 91,96 phần trăm, bằng ResNet-50, và thấp hơn một chút so với LS-Net khi chạy riêng.

[click]

## Slide 19 - What is left to do?  [9:44-10:07, 23 s]
Cuối cùng là các hạn chế. Chúng tôi mới dùng dữ liệu công khai, hồi cứu, và chỉ các lát cắt trục ngang có chứa tổn thương. Chúng tôi cũng mới đo trên một loại CPU. Tiếp theo, nhóm dự định làm nghiên cứu đa trung tâm, thêm phân vùng khối u, lượng tử hóa cho từng phần cứng, và đánh giá cùng bác sĩ chẩn đoán hình ảnh. Mã nguồn có ở đường link trên slide. Cảm ơn mọi người đã lắng nghe.
