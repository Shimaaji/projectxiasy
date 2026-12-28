using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

/// <summary>
/// 编辑器资源管理器，只有在开发时能使用该管理器加载资源
/// 发布时是无法使用编辑器相关脚本接口的
/// 编辑器只有同步加载的方法，没有异步加载
/// </summary>
public class EditorResManager : Singleton<EditorResManager>
{

    //1.加载单个资源
    public T LoadEditorRes<T>(string path) where T : Object
    {
        string suffixName = "";
        if (typeof(T) == typeof(GameObject)) 
        {
            suffixName = ".prefab";
        }
        T res = AssetDatabase.LoadAssetAtPath<T>(path + suffixName);
        return res;
    }
    //2.加载图集相关资源的
    public Sprite LoadSprite(string path, string spriteName)
    {
        Object[] sprites = AssetDatabase.LoadAllAssetRepresentationsAtPath(path);
        foreach (var sprite in sprites)
        {
            if (sprite.name == spriteName)
            {
                return sprite as Sprite;
            }
        }
        return null;
    }
    
    //加载图集文件中的所有子图片并返回给外部
    public Dictionary<string, Sprite> LoadSprites(string path)
    {
        Dictionary<string, Sprite> spriteDic = new();
        Object[] sprites = AssetDatabase.LoadAllAssetRepresentationsAtPath(path);
        foreach (var sprite in sprites)
        {
            spriteDic.Add(sprite.name, sprite as Sprite);
        }
        return spriteDic;
    }
}
